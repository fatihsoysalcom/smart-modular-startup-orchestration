import asyncio
import time

# --- Simulate a module/system that needs initialization ---
# In a Unity context, this could be a MonoBehaviour or ScriptableObject
# that initializes a specific game system (e.g., AudioManager, NetworkManager).
class InitializableModule:
    def __init__(self, name: str, dependencies: list[str] = None, init_time: float = 0.5):
        self.name = name
        self.dependencies = dependencies if dependencies is not None else []
        self.init_time = init_time
        self.is_initialized = False
        self.task = None # To hold the asyncio task for concurrent execution

    async def initialize(self):
        # Simulate asynchronous work, like loading assets, connecting to services, etc.
        print(f"[{time.time():.2f}] Initializing {self.name} (takes {self.init_time}s)...")
        await asyncio.sleep(self.init_time)
        self.is_initialized = True
        print(f"[{time.time():.2f}] {self.name} initialized.")

# --- The "Smart Bootstrapper" orchestrator ---
# This class manages the initialization order and concurrency of all modules.
# It ensures dependencies are met before a module starts, similar to how
# a Unity bootstrapper might manage scene loading or system setup.
class SmartBootstrapper:
    def __init__(self):
        self.modules: dict[str, InitializableModule] = {}
        self.initialized_modules: set[str] = set()
        self.running_tasks: dict[str, asyncio.Task] = {}

    def register_module(self, module: InitializableModule):
        if module.name in self.modules:
            raise ValueError(f"Module '{module.name}' already registered.")
        self.modules[module.name] = module

    async def bootstrap(self):
        print("\n--- Starting Smart Bootstrapping Process ---")
        start_time = time.time()

        # First, validate all declared dependencies are actually registered modules.
        for name, module in self.modules.items():
            for dep_name in module.dependencies:
                if dep_name not in self.modules:
                    raise ValueError(f"Dependency '{dep_name}' for '{name}' not registered.")

        # Loop until all modules are initialized.
        while len(self.initialized_modules) < len(self.modules):
            # Identify modules that are ready to be initialized.
            # A module is ready if:
            # 1. It's not yet initialized.
            # 2. It's not currently running.
            # 3. All its dependencies are already initialized.
            ready_to_start = []
            for name, module in self.modules.items():
                if (name not in self.initialized_modules and
                    name not in self.running_tasks and
                    all(dep in self.initialized_modules for dep in module.dependencies)): # Key dependency check
                    ready_to_start.append(module)

            # Start tasks for all currently ready modules concurrently.
            for module in ready_to_start:
                print(f"[{time.time():.2f}] Scheduling {module.name}...")
                module.task = asyncio.create_task(module.initialize())
                self.running_tasks[module.name] = module.task

            # If no modules are ready and no tasks are running, but not all modules are initialized,
            # it indicates a circular dependency or an unresolvable state.
            if not ready_to_start and not self.running_tasks:
                uninitialized = [name for name in self.modules if name not in self.initialized_modules]
                print(f"\n[{time.time():.2f}] ERROR: Bootstrapping stalled. {len(uninitialized)} modules remain uninitialized:")
                for name in uninitialized:
                    module = self.modules[name]
                    missing_deps = [dep for dep in module.dependencies if dep not in self.initialized_modules]
                    print(f"  - {name} (missing dependencies: {missing_deps})")
                raise RuntimeError("Bootstrapping failed due to unresolvable or circular dependencies.")

            # Wait for the first running task to complete before re-evaluating ready modules.
            if self.running_tasks:
                done, pending = await asyncio.wait(
                    self.running_tasks.values(),
                    return_when=asyncio.FIRST_COMPLETED
                )

                for task in done:
                    completed_module_name = None
                    for name, running_task in self.running_tasks.items():
                        if running_task == task:
                            completed_module_name = name
                            break
                    
                    if completed_module_name:
                        del self.running_tasks[completed_module_name]
                        self.initialized_modules.add(completed_module_name)
                        print(f"[{time.time():.2f}] {completed_module_name} finished. Total initialized: {len(self.initialized_modules)}/{len(self.modules)}")
                    else:
                        print(f"[{time.time():.2f}] WARNING: A completed task was not found in running_tasks.")

        end_time = time.time()
        print(f"\n--- Bootstrapping Finished. All {len(self.modules)} modules initialized in {end_time - start_time:.2f} seconds. ---")


async def main():
    bootstrapper = SmartBootstrapper()

    # --- Register modules with their dependencies and simulated initialization times ---
    # This setup simulates different systems in a Unity game, e.g., Core, Audio, UI, Network, Gameplay.
    # The 'Smart Bootstrapping' concept ensures they initialize in the correct order
    # and potentially in parallel where dependencies allow, optimizing startup time.

    # Modules with no dependencies can start immediately (e.g., core systems, loading screen UI)
    bootstrapper.register_module(InitializableModule("LoadingScreen", init_time=0.1))
    bootstrapper.register_module(InitializableModule("CoreSystems", init_time=0.2))

    # Modules depending on CoreSystems
    bootstrapper.register_module(InitializableModule("AudioManager", dependencies=["CoreSystems"], init_time=0.3))
    bootstrapper.register_module(InitializableModule("InputManager", dependencies=["CoreSystems"], init_time=0.1))
    bootstrapper.register_module(InitializableModule("NetworkManager", dependencies=["CoreSystems"], init_time=0.6))

    # Modules depending on multiple other systems
    bootstrapper.register_module(InitializableModule("UIManager", dependencies=["CoreSystems", "InputManager"], init_time=0.4))
    bootstrapper.register_module(InitializableModule("Analytics", dependencies=["CoreSystems", "NetworkManager"], init_time=0.2))

    # High-level game logic, depends on many foundational systems
    bootstrapper.register_module(InitializableModule("GameplayLogic", dependencies=["UIManager", "NetworkManager", "AudioManager"], init_time=0.5))
    bootstrapper.register_module(InitializableModule("GameModeManager", dependencies=["GameplayLogic"], init_time=0.1))

    await bootstrapper.bootstrap()

if __name__ == "__main__":
    asyncio.run(main())
