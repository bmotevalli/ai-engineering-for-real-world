---
name: ai-engineering-course
description: Write or review lessons and notebook examples for AI Engineering for the Real World. Use when developing a module page, continuing the course, or aligning existing lessons with the course layout.
---

# AI Engineering Course

Read the active module and course progress in [contents/AGENTS.md](../../AGENTS.md). Use the lessons in [Module 03](../../docs/module-03-ai-agents/index.html) as the reference for teaching concepts before offering notebook examples.

- Put each lesson's conceptual material directly on the module page. Give it a stable heading anchor and add it to the lesson navigator where one exists. A learner should be able to follow the full sequence of concepts by scrolling the page.
- Start with the mental model and explain when the pattern is useful. Use figures to show relationships, flowcharts for sequence and decision paths, tables to compare patterns or outcomes, and charts for quantities such as latency. Let the visual carry the explanation, with short labels and a caption that states what to notice. Label branches, units, and assumptions, and check that the result is readable at phone and desktop widths.
- Keep the explanation self-contained and end with a short checkpoint when useful.
- After the concepts, add a brief example with buttons to open the notebook and, when useful, download the `.ipynb`. Tell the learner what the notebook demonstrates and what to observe. Keep executable cells, their output, and step-by-step exercises in the notebook. An optional browser walkthrough belongs on its own linked page.
- Keep runnable notebooks in the corresponding playground. Open them through an absolute GitHub `blob` link and use a raw GitHub link for downloads because the course site publishes only `contents/docs/`. Verify the links, run new or changed notebook cells, and compare the lesson brief with what the notebook actually demonstrates.
