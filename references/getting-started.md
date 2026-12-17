# Get started / 开始使用

This skill uses the capabilities of the AI agent that loads it. It does not include a model subscription, Canvas login, browser access or API credentials.

## Automatic collection / 自动抓取什么

With authorised browser or Canvas access, ask the agent to automatically collect lecture slides, tutorial questions, official solutions, Final mock exams/past papers and the TXT transcript for every available recording. **Transcript means the written text of the lecture recording / 课堂文字稿**. It captures spoken explanations, examples and corrections that may not appear in the slides. The agent normally enters Lecture Capture/Echo360 or the school's equivalent, opens a recording, and uses Transcript → download TXT when offered. UI labels and availability vary; missing or restricted transcripts are reported.

有浏览器或 Canvas 访问能力时，直接要求 AI 自动抓取上述材料并按科目保存，不需要自己逐节打开录播。只有文件上传能力的助手，则先提供下载好的资料，再生成讲义。

Organise each subject into **Transcripts, Slides, Tutorials and Final Exam**. Keep each tutorial’s questions, answers and data together; inspect Final mock/sample exams, past papers and official answers explicitly. Use `collect only` to stop after downloading, with no HTML generation.

## Copy a prompt / 复制后开始

> 请使用这个 skill：整理我选定的 Canvas 课程资料，下载每节 lecture 的 TXT transcript，并按教学周生成详细的中英文 HTML。教授在课堂上补充、纠错或强调而 slides 没写出的内容也要放进去，并给出来源。先核对课程和教学周，再开始。

Already have files / 已有资料：

> 请使用这个 skill，把我上传的第 3 周 slides 和 transcript 做成详细中英文 HTML。所有解释、例题、解题步骤和教授补充都要双语，不要只翻译 slides。

Refresh / 更新：

> 更新这些课程新发布的资料和 transcript，只重做来源改变的每周 HTML，保留原文件和缺失说明。

## Choose the output language / 选择生成语言

Use `English only`, `中文` or `Chinese–English bilingual` in your request. A new guide follows your request, saved course choice or conversation language, in that order. Single-language mode does not need to generate another translation first; every mode retains the complete explanations, worked answers, transcript additions and source checks.

- **English only:** “Use this skill with my slides and lecture transcripts to create detailed weekly HTML guides entirely in English. Include all worked steps and lecturer additions with sources. Use English for headings, captions, answers and navigation too.”
- **中文：** “使用这个 skill，结合 slides 和完整 transcript，按教学周生成纯中文 HTML。正文、例题、解答、图注和界面都用中文，纳入教授补充并标注来源，保留必要技术术语和代码标识符。”
- **中英双语：** “生成完整中英双语讲义，每个概念和解题步骤都在两种语言中讲清楚。”

The author records the choice as `output_language: "en"`, `"zh"` or `"both"` in each guide JSON. Refresh keeps that choice unless you request a change. Bilingual HTML has display-language controls; single-language HTML contains only the chosen language.

## Claude and Claude Code / 安装

For [Claude custom skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude), choose Upload a skill, select the original ZIP and enable it. Add the course files in your study chat, never to the skill ZIP. Without an authorised Canvas connection, use these uploads. Download results before leaving a hosted workspace.

For [Claude Code](https://code.claude.com/docs/en/skills), put the extracted folder in `~/.claude/skills/`. Confirm that `~/.claude/skills/canvas-weekly-bilingual-study/SKILL.md` exists. Start a new session, then try `/canvas-weekly-bilingual-study Organise the files I selected and flag any missing lecture transcripts.` Codex uses `~/.codex/skills/` and `$canvas-weekly-bilingual-study`. Respect a custom skills directory if configured.

先用示例检查安装也可以。让助手只读 `examples/finance/demo-slides.txt` 和 `examples/finance/demo-transcript.txt`，指出老师补充了哪一句，给出行号。演示不需要 Canvas 登录。按科目导入自己的文件时，每门课单独建一个目录，保留原始文件。

## Import and check files / 导入与核对

Run from the skill directory, using absolute paths for the class files and a separate output directory. Choose the input yourself. The helper never searches your home folder. It omits midterms and videos unless requested with `--include-mst` or `--include-video`. It skips hidden files and symbolic links. Review proposed folders before relying on them. Folder counts cover the saved inventory for this course. Keep original exports and code projects together to preserve dependencies. The import helper copies files for study, not for running code.

```bash
python3 scripts/import_materials.py import "/path/to/Week 3.zip" --course Investments --out "/path/to/Study Archive"
python3 scripts/import_materials.py verify "/path/to/Study Archive/Investments"
python3 scripts/import_materials.py verify "/path/to/Study Archive/123 - Investments" --source canvas
```

A result of `files_verified` covers file bytes only. Code 2 means something is missing, changed or unresolved, or the input was invalid. The Canvas API and uploads have separate manifests. With only uploaded files, the helper cannot tell whether a class meeting or a whole week is missing. Timestamps and exam years still need evidence.

## Compatibility / 兼容方式

- **Codex / Agent Skills-compatible coding agents:** load the folder through the agent's normal skill mechanism. Scripts need Python 3.10+; extraction of PDF/PPTX optionally needs `pypdf`/`python-pptx`.
- **Claude:** upload a ZIP containing one skill folder with `SKILL.md` through custom skills, where supported. Tool availability depends on the workspace. [Official creation guide](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills), [usage guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude).
- **ChatGPT / file-capable chat:** upload the ZIP and ask it to unpack and follow `SKILL.md`, if its file tools support this. This is an instruction bundle, not a promise of automatic installation. If ZIP reading is unavailable, provide `SKILL.md` and the source files. If the chat cannot access your logged-in Canvas browser, upload downloaded slides/TXT and use existing-files mode.
- **Other agents:** need file reading to follow the skill. Automatic collection additionally needs an authorized browser/connector or configured Canvas API path. Creating downloadable HTML requires file creation/code execution; otherwise provide HTML source without claiming a file was created.

不要把密码或 token 发进聊天。已有登录浏览器的工作流不需要新建 API token。可选 API 脚本只从已配置的 `CANVAS_TOKEN` 环境变量读取凭据。

## Helpers / 辅助命令

```bash
python scripts/study_files.py extract-zip export.zip --out extracted-export
python scripts/study_files.py inventory "Study Archive" --out inventory.json
python scripts/study_files.py extract slides.pdf --out extracted/slides.json
python scripts/study_files.py extract lecture.txt --out extracted/transcript.json
python scripts/render_week.py render week-03.json --out week-03.html
```

The host AI reads sources and writes teaching content in the chosen language(s). Scripts perform deterministic file operations and never call a paid model API behind the scenes.
