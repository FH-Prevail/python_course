# A Walk Through Python For Data Analysts

**Sina Mirshahi · FH OÖ Campus Steyr · 3 December 2026**

Course material for one session of 1 hour 30 minutes for future data analysts who have not programmed before. In class you see Python read line by line, three business questions about an online shop answered by hand with pandas, and a coding agent, GitHub Copilot, doing the same work while we check what it decides on its own. Everything here is yours to repeat at home.

One invented shop carries the session: **Dachs Kaffee & Tee** sells coffee, tea and the gear around them. Its owner asks: **What sells best? When do we sell? Where do we sell?**

## Slides

[The slides as PDF](slides/A_Walk_Through_Python_For_Data_Analysts.pdf)

## Notebooks

| Notebook | What it is for | Open in Colab |
|---|---|---|
| [1 · Python Basics](notebooks/1_python_basics.ipynb) | variables, lists, conditions, loops and functions, each in a small cell with a task | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/FH-Prevail/python_course/blob/main/notebooks/1_python_basics.ipynb) |
| [2 · Analyse The Shop By Hand](notebooks/2_analyse_the_shop.ipynb) | load, explore, clean, transform, analyse and visualise the shop's export with pandas | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/FH-Prevail/python_course/blob/main/notebooks/2_analyse_the_shop.ipynb) |
| [3 · Let The AI Write The Code](notebooks/3_ai_writes_the_code.ipynb) | ask an AI for the same analysis, find a wrong line, group the customers with k-means, and check every result | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/FH-Prevail/python_course/blob/main/notebooks/3_ai_writes_the_code.ipynb) |

If a button does not open, copy the address: https://colab.research.google.com/github/FH-Prevail/python_course/blob/main/notebooks/1_python_basics.ipynb, https://colab.research.google.com/github/FH-Prevail/python_course/blob/main/notebooks/2_analyse_the_shop.ipynb, https://colab.research.google.com/github/FH-Prevail/python_course/blob/main/notebooks/3_ai_writes_the_code.ipynb. Or open [Colab](https://colab.research.google.com/), choose **File, Open notebook, GitHub** and type `FH-Prevail/python_course`.

**You need** a browser and a Google account. Nothing is installed on your computer.

**Keep your work:** in Colab choose **File, Save a copy in Drive** before you change anything.

**How the notebooks work:** run a cell with **Shift + Enter** and compare what you see with its `# CHECK` line. A **Your turn** is a small task; the closed **Our answer** cell below it shows our code after you tried. The last part of each notebook, **At home**, with its cells marked `# AT HOME`, is extra practice.

## A coding agent on the shop data

In class GitHub Copilot answered the questions of notebook 2 live: the quick question, the same question with our rules, and an interactive dashboard for the owner, built with Streamlit (a fourth round, customer groups with k-means, if there was time). [agent_demo/](agent_demo/README.md) has all four prompts, an extra round (a line an AI wrote that runs and is wrong), the files and a check for every round, so you can repeat them with Copilot or any other coding agent. Copilot is free for verified students: see the offers below.

## The data

Synthetic, built like a real export; the shop and its customers are invented. [data/README.md](data/README.md) describes every column and what is hidden in the file.

| File | What it is |
|---|---|
| [orders_2025.csv](data/orders_2025.csv) | every order line of 2025: 19,204 rows, 8 columns, 5,893 orders, 36 products, 7 countries |
| [make_dataset.py](data/make_dataset.py) | the generator, with a fixed seed |

Download the file with the **Download raw file** button on its GitHub page.

### Our four rules for this data

1. Remove repeated rows first.
2. A row with a negative Quantity is a return. Returns stay in: units and revenue count after returns.
3. An order is an invoice whose number does not start with C.
4. Rows without CustomerID stay in. Leave them out only for questions about customers.

With these rules the shop made **547,067 euro** in 2025, the best-selling product is **Coffee Capsules 20 pcs** (6,134 units), the best month is **December**, and most orders come from **Austria**. Notebook 2 shows how each rule changes these answers.

## Which AI for notebook 3?

Any you can use. The prompts are written for all of them. A coding agent such as Copilot works too: then use the rounds of [agent_demo/](agent_demo/README.md), which give it the files instead of a notebook.

- **Gemini in Colab:** in an empty code cell click **generate** in the grey line *Start coding or generate with AI*; the Gemini icon at the bottom of the notebook opens a chat that sees your notebook. Under an error you find **Explain error** and **Fix error**. You need a personal Google account and must be 18 or older; there is a daily limit. A university account may have it switched off.
- **A chat AI in another tab** (ChatGPT, Claude, Gemini, Copilot): paste the context block from the notebook first, then the prompt, and copy the code back into the notebook.

**Course data only.** What you type into an AI tool leaves your computer. For Colab, Google says that it collects your prompts, the related code and the generated output, and that human reviewers may read prompts and output. Never paste company data, personal data or passwords into a tool your organisation has not cleared.

## Where an AI can write code for you

Checked on 1 December 2026. Names, prices and free plans change every few months, so look at the linked page before you rely on a line of this table.

| Where the AI sits | Examples | To start for free |
|---|---|---|
| A chat in the browser | [ChatGPT](https://chatgpt.com/), [Claude](https://claude.ai/), [Gemini](https://gemini.google.com/) | all three have a free plan |
| Your notebook | Gemini in [Google Colab](https://colab.research.google.com/) | free with a personal Google account |
| Your editor | [GitHub Copilot](https://github.com/features/copilot/plans) in [Visual Studio Code](https://code.visualstudio.com/), [Cursor](https://cursor.com/), [Antigravity](https://antigravity.google/) | Copilot Free has a monthly limit; Cursor and Antigravity have free plans |
| An agent in a terminal or an app | the [GitHub Copilot app](https://github.com/features/copilot), [Claude Code](https://code.claude.com/docs/en/overview), [OpenAI Codex](https://chatgpt.com/codex/pricing), [OpenCode](https://opencode.ai/) | Copilot is free for verified students; Codex is in every ChatGPT plan, the Free plan with limited use; OpenCode is open source; Claude Code needs a paid Claude plan |
| An app builder | [Lovable](https://lovable.dev/), [Replit](https://replit.com/), [v0](https://v0.app/), [Bolt](https://bolt.new/) | most have a small free allowance |

Most examples are among the tools developers named most often in the [Stack Overflow Developer Survey 2026](https://survey.stackoverflow.co/2026/).

### Offers for students

Checked on 1 December 2026; read the conditions on the linked page.

- [GitHub Education](https://education.github.com/pack): **Copilot Student**, GitHub Copilot free for verified students, and many other tools; you verify with your university e-mail address. Then get the app at [github.com/features/copilot](https://github.com/features/copilot).
- [OpenAI Codex](https://chatgpt.com/codex/pricing): in every ChatGPT plan, the Free plan with limited use. No student offer for Austria was found.
- [Claude Code](https://claude.com/pricing): from the paid Claude Pro plan; free only if your university has a Claude education plan.
- [Google Antigravity](https://antigravity.google/pricing): a free plan for individuals, with a weekly limit.
- [JetBrains for students](https://www.jetbrains.com/academy/student-pack/): the PyCharm editor and the other JetBrains tools, free while you study.
- [Google Gemini for students](https://gemini.google/at/students/?hl=de): the Austrian page offers a free year of Google AI Plus to students of 18 or older, to be redeemed by 31 December 2026; it asks for a payment method and becomes a paid plan afterwards.

## Sources for part 3

- Andrej Karpathy coined "vibe coding" on [2 February 2025](https://x.com/karpathy/status/1886192184808149383) and wrote about "agentic engineering" on [4 February 2026](https://x.com/karpathy/status/2019137879310836075).
- Collins English Dictionary, [vibe coding](https://www.collinsdictionary.com/dictionary/english/vibe-coding), Word of the Year 2025.
- Simon Willison, [Not all AI-assisted programming is vibe coding](https://simonwillison.net/2025/Mar/19/vibe-coding/), 19 March 2025.
- Stack Overflow Developer Survey, AI sections of [2025](https://survey.stackoverflow.co/2025/ai) and [2026](https://survey.stackoverflow.co/2026/ai).
- METR, [Measuring the impact of early-2025 AI on experienced open-source developer productivity](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/), 10 July 2025, and the [update](https://metr.org/blog/2026-02-24-uplift-update/) of 24 February 2026.
- Veracode, GenAI Code Security Report [2025](https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals/) and [2026](https://www.veracode.com/blog/2026-genai-code-security-report-ai-risk/).
- Anthropic, [AI assistance and coding skills](https://www.anthropic.com/research/AI-assistance-coding-skills), 29 January 2026.
- Spracklen et al., [We Have a Package for You!](https://www.usenix.org/conference/usenixsecurity25/presentation/spracklen), USENIX Security 2025.
- The Register, [Vibe coding service Replit deleted production database](https://www.theregister.com/2025/07/21/replit_saastr_vibe_coding_incident/), 21 July 2025.
- Google, [Colab FAQ](https://research.google.com/colaboratory/faq.html), on the AI features and the data they collect.

### What two real AIs did with this data

We gave the quick question of notebook 3 to two AI coding agents, each with Python and only the raw export, on 30 November 2026. Their full answers are in [evidence/ai_answers/](evidence/ai_answers/). Both named the right product and month, and both reported 38 units more than our rules give, because they left the repeated rows in. One of them mentioned the repeated rows, the other did not.

## On your own computer

The session needs only Colab. To run the notebooks on your own computer install Python from [python.org](https://www.python.org/downloads/), then:

```
pip install -r requirements.txt
jupyter lab
```

The notebooks read `data/orders_2025.csv` from the folder next to them when it is there, and from this page otherwise.

`python3 scripts/verify_notebooks.py` runs all three notebooks and compares every `# CHECK` line with what the cell printed. `python3 analysis/build_evidence.py` recomputes every number the slides and notebooks quote.

## Picture credits

- Guido van Rossum: photo by Daniel Stroud, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Guido-portrait-2014.jpg).
- Andrej Karpathy: photo by Gladwin Analytics, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Andrej_Karpathy,_OpenAI.png).
- Two programmers at ENIAC, 1946: U.S. Army photo, public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Two_women_operating_ENIAC_(full_resolution).jpg).
- Visual Studio Code: screenshot by Blocky Player, [CC0](https://creativecommons.org/publicdomain/zero/1.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:The_VSCode_User_Interface.png), cropped.
- PyCharm: screenshot by VulcanSphere, [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:PyCharm_2021.1_Community_Edition_screenshot.png), cropped.
- Spyder: screenshot by زاهد فتحی زاده, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Spyder_IDE.png), cropped.
- Jupyter: screenshot by Andrey Yakimchik, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Jupyter_Notebook.png), cropped.
- The Python installer for Windows: screenshot (an older version) from the [Python documentation](https://docs.python.org/3/using/windows.html), © Python Software Foundation, [PSF License](https://docs.python.org/3/license.html).
- The flower in notebook 3 is a sample image of scikit-learn, published on Flickr under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).
- Screenshots: Google Colab with the notebooks of this course; a Claude Code session on the course data; the GitHub Copilot app; python.org/downloads on 2 December 2026.
