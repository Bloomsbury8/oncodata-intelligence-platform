# oncodata-intelligence-platform
An integrative data engineering, data science and bioinformatics platform for precision oncology research.

## Documentation

The scientific and technical documentation is maintained as a self-contained Quarto book in `docs/`, separate from the software project. To preview it locally, install [Quarto](https://quarto.org/docs/get-started/) and run the following command from the repository root:

```bash
quarto preview docs
```

The generated HTML is written to `docs/_book/` and is not tracked by Git.

## Repository organization

- [`docs/`](docs/): platform-level documentation (definition and purpose, scientific and technological context, project catalog, and references).
- `projects/<project>/` (planned): individual projects, each with its own code, README, technical documentation and reports. Directories will be added when projects are defined.

The project catalog in the Quarto book will link to individual developments as they become available.
