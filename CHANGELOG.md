# Changelog

Notable changes per release, newest first. Versions follow [Semantic Versioning](https://semver.org/) and every
release is a git-flow tag (`git tag`); commits follow [Conventional Commits](styleguide.md). Releases before
v1.0.0 are only recorded as tags and in `git log`.

## v1.1.0 — 2026-12-07

**One dependency fewer.** The FAISS retriever drops the archived `langchain-community` package. Upgrading needs only
`uv sync`, unless your code reached into `Retriever.vectorstore`: it now has `add_documents` and `similarity_search`.

### Changed
- **The retriever no longer needs `langchain-community`**, which is archived. `Retriever` keeps its API and now keeps
  its vectors in a small `FaissStore` (an exact FAISS index, `faiss-cpu` used directly). Building an empty retriever
  no longer spends an embeddings call on a placeholder document. `Retriever.vectorstore` is now that `FaissStore`
  (`add_documents`, `similarity_search`) instead of LangChain's `FAISS`.
- Dependencies: `langchain-community` removed; `numpy` declared, since the retriever imports it directly.
- Retriever tests use real FAISS with offline keyword embeddings instead of a fake store.

## v1.0.1 — 2026-12-07

**AI Open Toolkit, part of the AI Open family.** The display name is now AI Open Toolkit, next to
[AI Open Platform](https://github.com/angelmtenor/ai-circus-framework), [AI Open Training](https://github.com/angelmtenor/ai-open-training)
and [AI Open Starter](https://github.com/angelmtenor/ai-circus-template). The repository, the `ai-circus` package on
PyPI and its imports keep their names: upgrading needs nothing.

### Changed
- README: the family's tagline and a note on the name under the title; the suite table becomes the AI Open family.
- Documentation site, landscape, styleguide, package description and the environment check's banner use the new
  names. The Platform's RAG scenario that indexed the old reference notes now indexes the course modules.

## v1.0.0 — 2026-12-07

**The first stable release, and a new role.** ai-circus is now the compact reference backend of a four-repo suite:
[AI Open Training](https://github.com/angelmtenor/ai-open-training) teaches, [ai-circus-template](https://github.com/angelmtenor/ai-circus-template)
starts projects, [AI Open Framework](https://github.com/angelmtenor/ai-circus-framework) runs the full platform, and
this repo stays a small example you can read in an afternoon. From here on, [Semantic Versioning](https://semver.org/)
covers its `make` targets, its console scripts and the `settings.yaml` format. Upgrading from v0.2.1 needs nothing
beyond `uv sync`: no code changed.

### Changed
- **The repo's role in the suite:** the README now presents ai-circus next to
  [AI Open Training](https://github.com/angelmtenor/ai-open-training) (the course),
  [ai-circus-template](https://github.com/angelmtenor/ai-circus-template) (the scaffold) and
  [AI Open Framework](https://github.com/angelmtenor/ai-circus-framework) (the platform), and says what is inside.
- **`reference/`:** the five-part learning itinerary gives way to the course. `reference/README.md` maps each old
  note to the course module that covers it, and `reference/landscape.md` keeps what the course does not cover:
  infrastructure as code, explainability beyond SHAP, the Python data science toolbox and the GenAI tool landscape.
- **Guidance brought up to date:** Ubuntu 24.04 LTS or newer (26.04 LTS recommended), as in the course and the
  framework; k3s/k3d instead of minikube; Streamlit, Prefect, Dask and fuzzywuzzy stay as options with the reasons to
  pick them or not, no longer as defaults.
- **Dependencies:** every package upgraded to its latest version, with a `filelock>=4.3.3` floor (`uv audit` fails
  below it, as it did in the framework's CI).
- **Commit style:** `styleguide.md` and `commitlint.config.mjs` now match the template and the framework (the
  `data` type is gone; use `feat` or `setup`).
- **CI:** `astral-sh/setup-uv` v10.4.2 and `anchore/sbom-action` v0.24.4, pinned by commit SHA.

### Added
- **Documentation website** at [angelmtenor.github.io/ai-circus](https://angelmtenor.github.io/ai-circus/):
  MkDocs Material built from the repository's own Markdown (`mkdocs.yml`, `scripts/docs_site_hooks.py`), published
  by `.github/workflows/docs.yml`; `make docs` and `make docs-build` run it locally.
- This changelog.

### Removed
- `reference/00-itinerary.md` to `reference/04-genai.md` (still in the history: `git show v0.2.1:reference/`).
- `create_new_uv_project.sh`: start a new project from
  [ai-circus-template](https://github.com/angelmtenor/ai-circus-template) instead.
