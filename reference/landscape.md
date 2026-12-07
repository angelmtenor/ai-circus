# Landscape: tools and reading beyond the course

A curated map of what [AI Open Training](https://angelmtenor.github.io/ai-open-training/) does
not teach: alternatives to the tools the course picks, deeper reading, and the wider tool
landscape. Each entry comes from hands-on use in real projects. Where a tool is a valid option but
no longer my default, the note says why.

Where a tool runs in [AI Open Framework](https://github.com/angelmtenor/ai-circus-framework), the
entry says so: the framework is the place to see it working at full scale.

## Engineering and infrastructure

### Diagramming

The course and the framework draw diagrams as code (Mermaid, SVG). For whiteboard-style sketches:

* **Excalidraw:** <https://excalidraw.com>
* **draw.io:** <https://app.diagrams.net>
* **swimlanes.io** (sequence diagrams from text): <https://swimlanes.io>

### CI/CD beyond GitHub Actions

The course uses GitHub Actions. The same gates (lint, tests, CVE audit, image scan) port to:

* **GitLab CI/CD:** <https://docs.gitlab.com/ci/>
* **Jenkins:** <https://www.jenkins.io/doc/pipeline/tour/>

### Kubernetes

* **Kubernetes Basics** (official tutorial): <https://kubernetes.io/docs/tutorials/kubernetes-basics/>
* **k3s** (lightweight, production-grade Kubernetes): <https://k3s.io> and **k3d** (k3s in Docker,
  for a laptop): <https://k3d.io>. This is the default local cluster in the course (module 16) and
  in the framework; it replaces minikube, which these notes used to recommend.
* **Lens** (desktop UI for clusters): <https://lenshq.io>

### Infrastructure as code

Not covered by the course, which stops at a k3s VM:

* **Terraform:** <https://developer.hashicorp.com/terraform>, or its open-source fork
  **OpenTofu:** <https://opentofu.org>
* **AWS CloudFormation:** <https://aws.amazon.com/cloudformation/getting-started/>

### Cloud and developer environments

* **LocalStack** (AWS services emulated locally, for tests): <https://github.com/localstack/localstack>
* **Coder** (self-hosted remote dev environments): <https://github.com/coder/coder>

### API tools

* **Swagger Editor:** <https://editor.swagger.io/>. FastAPI already serves its OpenAPI docs at `/docs`.
* **Postman:** <https://www.postman.com/>, or **Bruno** (offline, collections in git):
  <https://www.usebruno.com/>
* **JWT.io** (decode a token while debugging auth): <https://jwt.io>

### Further reading

* [Design Patterns in Python — refactoring.guru](https://refactoring.guru/design-patterns/python)
* [Python Code Quality: Tools & Best Practices — Real Python](https://realpython.com/python-code-quality/)
* [Coding 102: Writing code other people can read — Stack Overflow Blog](https://stackoverflow.blog/2023/02/13/coding-102-writing-code-other-people-can-read/)
* [Efficient Python for Data Scientists](https://github.com/youssefHosni/Efficient-Python-for-Data-Scientists)
* [16 Software Engineering Principles I Ignored for Too Long](https://medium.com/pythoneers/16-software-engineering-principles-i-ignored-for-too-long-a69d32f1a52e)

## Machine learning and data science

### Courses and books

* [Kaggle Learn](https://www.kaggle.com/learn/overview), especially
  [Machine Learning Explainability](https://www.kaggle.com/learn/machine-learning-explainability)
* [Applied Data Science with Python — University of Michigan](https://www.coursera.org/specializations/data-science-python)
* [Google Machine Learning guides](https://developers.google.com/machine-learning/guides/)
* **Deep Learning** (Goodfellow, Bengio, Courville): <https://www.deeplearningbook.org/>
* **Deep Learning with Python** (Chollet)
* **Interpretable Machine Learning** (Molnar): <https://christophm.github.io/interpretable-ml-book/>

### Rules of thumb

The course teaches the workflow; these are the reminders I keep coming back to.

* Start simple and get a baseline first. Document every experiment, failures included.
* Never touch the test set during feature engineering; scale and encode inside the CV folds.
* Imbalanced data: stratified splits, F1 or PR-AUC, `class_weight` before resampling.
* Splits: 60/20/20 (train/validation/test) when data allows; 70/30 at minimum.
* Error analysis: plot learning curves, read the misclassified examples by hand, and turn the
  patterns you find into new features.
* Neural networks: sigmoid output for binary classification, He initialisation with ReLU, batch
  normalisation to ease optimisation; an embedding of roughly `√(distinct values)` dimensions is a
  good first guess.

### Explainability in depth

The course uses SHAP (module 04). Beyond it:

* **Interpretability vs explainability.** Interpretability is seeing cause and effect (what goes
  in, what comes out); explainability is describing *why* in human terms. A chemistry experiment
  is interpretable when you see the colour change, and explainable once you know the molecular
  reaction behind it.
* **Permutation importance** (model-agnostic): shuffle one feature in the validation set and
  measure the drop in score. Prefer it, or SHAP, to the impurity importance of tree models, which
  is biased towards high-cardinality features. Correlated features share their importance: cluster
  them and keep one per cluster
  ([scikit-learn example](https://scikit-learn.org/stable/auto_examples/inspection/plot_permutation_importance_multicollinear.html)).
* **LIME:** local explanations from a simple model fitted around one prediction.
* **ELI5:** inspection and debugging of scikit-learn models.
* **InterpretML:** glass-box models such as the Explainable Boosting Machine (EBM):
  <https://github.com/interpretml/interpret>
* **shapiq:** Shapley interactions between features.
* [Awesome Production Machine Learning](https://github.com/EthicalML/awesome-production-machine-learning)
  · [Ethical AI principles](https://ethical.institute/principles.html)

### The Python data science toolbox

| Category | Libraries |
|---|---|
| Data handling | pandas, Polars, NumPy, DuckDB, networkx |
| Machine learning | scikit-learn, LightGBM, XGBoost, SHAP |
| Deep learning | PyTorch, Keras; ONNX Runtime to serve |
| NLP | Hugging Face `transformers` and `sentence-transformers`, spaCy, NLTK, gensim |
| Visualisation | matplotlib, seaborn, Plotly, missingno |
| Experiment tracking and tuning | MLflow, Optuna |
| APIs and data models | FastAPI, Pydantic, SQLModel |
| CLIs | Typer |
| Scraping and browser automation | Playwright, Beautiful Soup |
| Workflow orchestration | Prefect, Dagster, Airflow |
| Scaling out | Polars and DuckDB first; Dask or Ray when one machine is not enough |
| Dashboards and quick apps | Streamlit, Gradio |
| String similarity | RapidFuzz (or `thefuzz`, the renamed fuzzywuzzy) |

Notes from experience:

* **Streamlit** is still a fast way to build a data app or a prototype, and a good way to learn.
  For a product UI I now recommend **React**: with coding agents (Claude Code and similar), a React
  frontend costs little more to build than a Streamlit one, and it scales in design, state and
  performance. The framework's UI is React.
* **Prefect, Dagster or Airflow** pay off once you have several scheduled pipelines with
  dependencies. For one or two jobs, a Kubernetes CronJob or a Makefile target is enough (the
  course's module 16 uses a CronJob for nightly retraining).
* **Dask** is rarely needed now: Polars and DuckDB handle tens of GB on one machine.

Older tools you may still meet in existing projects: Talos and Hyperas (Keras hyperparameter
search, now Optuna or KerasTuner), livelossplot (training curves in notebooks), AutoKeras, Ludwig
(declarative deep learning), fancyimpute (imputation), chardet (text encoding detection),
GluonNLP (built on MXNet, which Apache retired in 2023).

## Generative AI

### Learning

* [DeepLearning.AI short courses](https://www.deeplearning.ai/short-courses/): pick recent ones on
  agents, MCP and evaluation. The course follows DeepLearning.AI's AI Engineering Skills Map.
* [LangChain Academy](https://academy.langchain.com/): LangChain and LangGraph foundations.
* [Anthropic Academy](https://anthropic.com/learn): Claude Code and the Claude API.
* [GitHub Skills](https://skills.github.com/) and the
  [GitHub Copilot docs](https://docs.github.com/en/copilot).
* [Prompt Engineering Guide: RAG](https://www.promptingguide.ai/research/rag)

### Staying current

* **The Batch** (DeepLearning.AI newsletter): <https://www.deeplearning.ai/the-batch/>
* **Artificial Analysis leaderboards** (quality, price and speed per model):
  <https://artificialanalysis.ai/leaderboards/models>

### Pitfalls I keep seeing

* Chatbots that answer everything without detecting intent first.
* Python backends far more complex than the problem.
* Home-made authentication instead of a managed identity provider (the framework uses Keycloak).
* No structured outputs, so tool calls break at random.

### Tool landscape

| Area | Tools | In the framework |
|---|---|---|
| Agent frameworks | [LangGraph](https://github.com/langchain-ai/langgraph), [LangChain](https://python.langchain.com/docs/), [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) | LangChain `create_agent` on LangGraph (`rag-agent`, `form-agent`, `assistant`) |
| Agent UI | [CopilotKit](https://www.copilotkit.ai/) and the AG-UI protocol, [Chainlit](https://github.com/Chainlit/chainlit), [Open WebUI](https://github.com/open-webui/open-webui), [LibreChat](https://github.com/danny-avila/LibreChat) | AG-UI + CopilotKit; Open WebUI and LibreChat as optional chat UIs |
| Model Context Protocol | [The specification](https://modelcontextprotocol.io), [FastMCP](https://gofastmcp.com), [LangChain MCP adapters](https://docs.langchain.com/oss/python/langchain/mcp) | MCP gateway and `libs/mcp-kit` |
| LLM gateways | [LiteLLM](https://github.com/BerriAI/litellm), [Agentgateway](https://github.com/agentgateway/agentgateway), [OpenRouter](https://openrouter.ai/) | LiteLLM (`llm-gateway`) |
| Evaluation and tracing | [Langfuse](https://langfuse.com), [Opik](https://github.com/comet-ml/opik), [Giskard](https://github.com/Giskard-AI/giskard-oss) | Langfuse |
| Voice | [Pipecat](https://github.com/pipecat-ai/pipecat) (real-time voice and multimodal agents) | Own voice service (`agui-voice`) |
| Local models | [Ollama](https://ollama.com/), [vLLM](https://github.com/vllm-project/vllm), [llmfit](https://github.com/AlexsJones/llmfit) (will this model fit in my (V)RAM?) | Ollama and vLLM behind the gateway |
| Vector stores | [Qdrant](https://qdrant.tech), [pgvector](https://github.com/pgvector/pgvector), [OpenSearch](https://opensearch.org/), Milvus, FAISS, Weaviate, Pinecone | Qdrant |
| Codebase understanding | [graphify](https://graphify.net/) (a codebase as a queryable knowledge graph) | |
| Research assistants | [Perplexity](https://www.perplexity.ai/) | |
| Managed agent runtimes | AWS Bedrock AgentCore: [runtime docs](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agents-tools-runtime.html), [workshop](https://catalog.workshops.aws/agentcore-deep-dive/en-US), [samples](https://github.com/awslabs/amazon-bedrock-agentcore-samples) | |
