# Canvas Study Kit

Download slides, tutorials and exam papers from the Canvas courses you choose. If you already have the files, drop in a Canvas export or a few PDFs and lecture transcripts. You can stop after sorting the files or ask for notes on one teaching week.

从 Canvas 下载你选的课程资料。已经有课件了？把导出包或文件交给助手就行。想知道老师上课补充了什么，可以把录课文字稿也放进去，按周整理成带页码和出处的讲义。

[Download v1.4.0](https://github.com/xuboxia/canvas-weekly-bilingual-study/releases/download/v1.4.0/canvas-weekly-bilingual-study-v1.4.0.zip) · [H1 Potential](https://h1potential.com/#canvas) · [Setup and examples](references/getting-started.md)

## Where to install it

| App | Installation |
| --- | --- |
| Claude | Upload the intact ZIP as a [custom skill](https://support.claude.com/en/articles/12512180-use-skills-in-claude) and enable it. Attach the class files you want to use. Your workspace needs Skills and file tools. |
| Claude Code | Extract the folder to `~/.claude/skills/canvas-weekly-bilingual-study/`. In a new local session, type `/canvas-weekly-bilingual-study` followed by your request. |
| Codex | Place the extracted folder under `~/.codex/skills/` and start a new session with `$canvas-weekly-bilingual-study`. |

Claude 网页版可以在技能设置里直接上传 ZIP。Claude Code 和 Codex 需要解压，确认技能目录下一层就是 `SKILL.md`。旧版本先备份，学习资料另存。下载学校文件需要你授权的访问方式，网页版通常看不到你在本机登录的 Canvas。

## What to ask

> 只下载我这门课已发布的课件、习题和期末资料。把能拿到的录课文字稿也存下来，列出缺的文件。先不用做讲义。

> I’ve attached the Week 3 slides and transcript. Explain the worked example on slide 12 in English. Mark anything the lecturer added and cite the transcript lines.

> 这份是我导出的 Canvas 压缩包。把历年卷和对应答案放在一起。第 3 周讲义用中英双语，其他周先别做。

With no Canvas access, the skill works with your own files. Never paste a login, cookie or API token into a chat. Use course materials only where your school allows them to be processed.

## Simple folders / 简单分类

Each subject has **Transcripts · Slides · Tutorials · Final Exam**. Questions, official answers and supporting files for a tutorial stay together. Final includes published mock/sample exams, past papers, answer keys, formula sheets and instructions. Existing MST files remain in `_Archive/Other`; do not collect new MST materials unless requested. Exports and technical records stay under `_Archive`.

每门课只需看四类：课堂文字稿、讲义、习题、期末考试。同一次 tutorial 的题目、答案和配套文件放在一起；Final 收集已发布的模拟卷、历年卷、官方答案和公式表。

**Collect only / 只抓取：** “Use this skill to collect my Canvas materials into Transcripts, Slides, Tutorials and Final Exam. Include published Final mock exams, past papers and official answers. Do not generate HTML.”

## What is a transcript? / Transcript 是什么？

A lecture transcript is the **written text of a lecture recording**. It can contain the teacher's spoken examples, corrections and explanations that are absent from the slides. With authorised browser access, the agent opens each available recording in Lecture Capture/Echo360 (or the school's equivalent), finds Transcript and downloads TXT where available. Access and download labels vary by school; recordings without an available transcript are reported as gaps.

**Transcript 就是课堂录音的文字稿。** 很多内容只在老师讲课时出现，slides 上没有。这个 skill 会指导有访问能力的 AI 进入每节可访问的录播，下载可用的 TXT 文字稿，再与该周 slides 合起来写讲义。学校未生成或不允许下载的文字稿会明确标记，不会假装已经抓取。

## Two worked examples / 两类成品示例

Open [the example index](examples/index.html) after downloading the ZIP; GitHub shows HTML source rather than rendering the guide.

| Example | What the guide explains | Files |
| --- | --- | --- |
| Finance / 金融 | Cash-flow timing, discounting, NPV and a worked timing change / 现金流、折现、净现值及收款推迟的影响 | [HTML](examples/finance/week-01.html) · [JSON](examples/finance/week-01.json) |
| Coding / 编程 | Reference copying, mutation, reassignment and program output / 引用复制、修改对象、重新赋值与程序输出 | [HTML](examples/week-01.html) · [JSON](examples/week-01.json) |

Both use original synthetic slides and transcripts, with full explanations, worked answers and source citations. They demonstrate the same course-neutral workflow; the skill is not limited to these subjects. 两类示例均为原创演示，并非真实课程记录。

The finance arithmetic uses a fictional case. For the general NPV method, see [OpenStax, Principles of Finance 2e, §16.2](https://openstax.org/books/principles-finance-2e/pages/16-2-net-present-value-npv-method).

## Choose your guide language / 选择讲义语言

Choose English, Chinese or both. An existing course preference takes priority over the conversation language. You can change it in your request. All three modes include the same full explanations, worked answers and source-backed lecturer additions. English-only and Chinese-only modes author only the requested language; you do not need to generate an unused translation first.

| Mode / 模式 | Add to your prompt / 在提示词中说明 |
| --- | --- |
| English only | “Generate the guides entirely in English, including examples, answers, captions and navigation.” |
| 中文 | “只生成中文版，正文、例题、答案、图注和界面都用中文；保留必要的技术术语和代码标识符。” |
| 中英双语 / Bilingual | “Generate complete Chinese and English explanations for every concept and worked step.” |

例如：**“使用这个 skill，按周生成纯英文 HTML 讲义，包含教授补充和完整例题。”** 即使提示词用中文，成品也会按明确要求只用英文。双语成品支持显示切换；单语成品只包含所选语言。

## What it includes

- Browser workflow for Canvas, Lecture Capture/Echo360 and linked teaching resources.
- Optional read-only Canvas API collector with pagination, hashed downloads and refresh support.
- Safe ZIP extraction, draft classification, PDF/PPTX/text/notebook extraction helpers.
- Teaching-week mapping and full-source coverage guidance.
- A language-selectable authoring contract, provenance checks and offline HTML renderer.
- [Finance and Coding examples](examples/index.html), original demo slides/transcripts and automated helper tests.

This is an **agent workflow**, not a standalone AI service. Your assistant reads the sources and writes the explanations. The included scripts do deterministic file operations and rendering; they do not call paid model APIs. Browser collection uses whichever authorised browser/connector tools your assistant actually provides. The Canvas API helper does not download Echo360/Ed content automatically; those are separate browser steps.

## Compatibility

Works with file-capable agents such as Codex, Claude and ChatGPT where the necessary tools are available. Custom-skill installation and ZIP/file handling vary by product. Ordinary file-upload chat cannot automatically control your logged-in Canvas browser. See [compatibility and fallback instructions](references/getting-started.md).

Python helpers require Python 3.10+. Only PDF/PPTX extraction needs optional packages (`pypdf`, `python-pptx`); you can use the assistant's existing document tools instead.

```bash
python scripts/import_materials.py import "Week 3" --course Investments --out "Study Archive"
python scripts/import_materials.py verify "Study Archive/Investments"
python scripts/study_files.py inventory "Study Archive" --out inventory.json
python scripts/render_week.py validate examples/week-01.json
python scripts/render_week.py render examples/week-01.json --out examples/week-01.html
python -m unittest discover -s tests -v
```

## Source fidelity and privacy

“More detailed” means complete explanations and worked reasoning, not padded summaries. Lecturer additions require transcript evidence; the model's own examples are labelled teaching expansions. Missing sources remain visible. Structural validation cannot prove factual accuracy or translation quality; the agent must compare the final guide with the originals.

Use materials you are authorised to access. Keep course files, transcripts and derived guides in your own study archive. This repository contains only reusable instructions, original code and synthetic demonstration content. H1 Potential does not receive your course files through the download page. Never paste Canvas passwords or API tokens into chat. The optional API collector reads only an already-configured `CANVAS_TOKEN` environment variable.

## License

[MIT](LICENSE) for the skill's original instructions, code and demo content. Third-party course materials retain their own rights and are not included or relicensed.

## Changes in 1.4.0

The offline importer accepts selected files, folders, ZIPs and Canvas IMSCC exports. It writes `uploads.json` separately from the API manifest. A refresh checks the on-disk copy before reusing it. If a file changed locally, it stays intact and a verified download gets its own name. Modules can point to published pages missing from the Pages list. A course with no discovered files is reported as incomplete.
