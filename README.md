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
- [`projects/`](projects/): individual project entry points for [Data Hub](projects/data-hub/), [Genomics](projects/genomics/), [Pharmacogenomics](projects/pharmacogenomics/) and [Evidence](projects/evidence/). Each will maintain its own code, README, technical documentation and reports as implementation progresses.

The project catalog in the Quarto book links to each project directory. The initial project definitions are available; software implementation is pending.
