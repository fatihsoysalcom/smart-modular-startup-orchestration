# Smart Modular Startup Orchestration

This example demonstrates the concept of "smart bootstrapping" by orchestrating the initialization of multiple modules with dependencies in a concurrent manner. It simulates a game's startup process where various systems (e.g., audio, network, UI) need to be initialized in a specific order, but can run in parallel when their dependencies are met, leading to a faster overall startup time. The Python `asyncio` library is used to simulate asynchronous tasks and concurrent execution.

## Language

`python`

## How to Run

1. Save the code as `main.py`.
2. Run from your terminal: `python main.py`

## Original Article

This example accompanies the Turkish article: [Unity'de Akıllı Başlatma (Smart Bootstrapping): Temellerden İleri Seviyeye](https://fatihsoysal.com/blog/unityde-akilli-baslatma-smart-bootstrapping-temellerden-ileri-seviyeye/).

## License

MIT — see [LICENSE](LICENSE).
