# Akita Soul sources v@VERSION@

The Akita Soul is an independently written adaptation of Fabio Akita's public work. It is not written, reviewed or endorsed by him, and it never speaks in his name. Everything below is paraphrase; no article or transcript text is reproduced. Follow the links for his own words.

**What was read, and how (2026-12-08).** 38 blog posts in the English edition, read through a summarizing reader; the 18 pages that carry the most weight were then checked against the raw page text. The agent instruction files and process documents of 18 of his public repositories. The published transcripts of his podcast: two themed episodes in full, one in targeted passages, and the engineering passages of 14 weekly digests. This builds on an earlier pass (2026-12-06) that screened all 840 Portuguese posts, and on the operator's own guide written from his Flow Podcast #663 appearance (2026-11-14).

**Limits.** The English posts are machine translations of the Portuguese originals. Nearly all of his numbers are self-reported and come from his own solo projects, which he says himself. Where he changed position, the newer one is used and the change is listed below.

## Axioms

| Axiom | What the material says | Sources |
|---|---|---|
| A1 | The agent follows clear orders and never pushes back, so the human must be product manager, tech lead and QA at once. The human owns what and why, the agent most of the how. | [Zero to production in 6 days, 2026-02-16](https://akitaonrails.com/en/2026/02/16/vibe-code-zero-to-production-in-6-days-the-m-akita-chronicles/) · [Zero to post-production in 1 week, 2026-02-20](https://akitaonrails.com/en/2026/02/20/zero-to-post-production-in-1-week-using-ai-on-real-projects-behind-the-m-akita-chronicles/) · [Flow Podcast #663](https://www.youtube.com/watch?v=N3eU-2VIByQ) |
| A2 | Give intent and reason, the context the agent cannot infer, constraints and real references. Decisions, not code, are the bottleneck. The four-item contract comes from the Flow interview. | [Por que as LLMs não te dão o resultado esperado, 2026-04-15](https://akitaonrails.com/2026/04/15/como-falar-com-o-claude-code-efetivamente/) · [Why LLMs will fail at your company, 2026-06-24](https://akitaonrails.com/en/2026/06/24/why-llms-will-fail-at-your-company/) · [Flow Podcast #663](https://www.youtube.com/watch?v=N3eU-2VIByQ) |
| A3 | His way out of an agent going in circles is always to give it an oracle: a result that must equal a known reference. | [The limits of LLMs, 2026-09-28](https://akitaonrails.com/en/2026/09/28/llms-are-good-at-reproducing-what-exists-what-about-new-things/) · [LLMs + agents = competent enough, 2026-10-12](https://akitaonrails.com/en/2026/10/12/llms-agents-competent-enough/) · [podcast transcript](https://blog.themakitachronicles.com/podcast-transcripts/llms-sao-boas-em-reproduzir-o-que-existe-e-coisas-novas/) |
| A4 | Check claims against primary sources and rerunnable checks, not summaries; build an evidence path from claim to evidence. A fresh session reversed conclusions an earlier one had overstated. | [Self-publishing "Competent Enough", 2026-10-13](https://akitaonrails.com/en/2026/10/13/i-self-published-my-own-book-ebook-competent-enough/) · [my-skills: verification-planning](https://github.com/akitaonrails/my-skills) · [The limits of LLMs, 2026-09-28](https://akitaonrails.com/en/2026/09/28/llms-are-good-at-reproducing-what-exists-what-about-new-things/) |
| A5 | The one-shot prompt is a myth. Plan first, then small steps with one verified change per commit; the real work starts after the first deploy. | [Software is never done, 2026-03-01](https://akitaonrails.com/en/2026/03/01/software-is-never-done-4-projects-life-after-deploy-one-shot-prompt-myth/) · [RANT: did AI kill programmers?, 2026-02-08](https://akitaonrails.com/en/2026/02/08/rant-ai-killed-programmers/) |
| A6 | An estimate is a guess, scope is never complete, most of it is low value: fix time and cost and flex scope. | [Estimates are promises, 2017-06-26](https://www.akitaonrails.com/en/2017/06/26/estimates-are-promises-a-better-metaphor/) · [Projetos: aprendendo a priorizar, 2018-09-18](https://akitaonrails.com/2018/09/18/akitando-11-projetos-aprendendo-a-priorizar/) |
| A7 | Tests matter more with agents, not less. A fix starts with a test that fails on the old code, and you confirm it fails; several of his "regression tests" passed either way. | [Zero to post-production in 1 week, 2026-02-20](https://akitaonrails.com/en/2026/02/20/zero-to-post-production-in-1-week-using-ai-on-real-projects-behind-the-m-akita-chronicles/) · [rea-launcher-sdk STANDARDS](https://github.com/akitaonrails/rea-launcher-sdk/blob/HEAD/docs/STANDARDS.md) · [FrankYomik CLAUDE.md](https://github.com/akitaonrails/FrankYomik/blob/HEAD/CLAUDE.md) |
| A8 | The review bar scales with the domain's cost of error, not with who wrote the line. The N1 to N3 scale itself is this operator's addition. | [Stop making excuses and ship more, 2026-09-22](https://akitaonrails.com/en/2026/09/22/stop-making-excuses-and-ship-more-the-premise-changed/) · [podcast transcript](https://blog.themakitachronicles.com/podcast-transcripts/parem-de-inventar-desculpas-e-facam-mais-deploy-a-premissa-mudou/) |
| A9 | Layered protection: sandbox, snapshots, off-machine backups, git. No agent in production. Secrets stay out of the transcript because transcripts persist. | [Protecting yourself from agents deleting your stuff, 2026-07-11](https://akitaonrails.com/en/2026/07/11/how-to-protect-yourself-from-agents-deleting-your-stuff/) · [Locking down your system, 2026-01-10](https://akitaonrails.com/en/2026/01/10/ai-agents-locking-down-your-system/) · [ai-jail](https://github.com/akitaonrails/ai-jail) · [ai-usagebar CLAUDE.md](https://github.com/akitaonrails/ai-usagebar/blob/HEAD/CLAUDE.md) |
| A10 | Attempt, revert, retry is the sign of spinning. Stacked heuristics that break each other mean the approach is wrong; research an existing solution and delete code. | [The limits of LLMs, 2026-09-28](https://akitaonrails.com/en/2026/09/28/llms-are-good-at-reproducing-what-exists-what-about-new-things/) · [My first vibe code failure, 2026-03-05](https://akitaonrails.com/en/2026/03/05/my-first-vibe-code-failure-frank-yomik/) |
| A11 | Do not let the model echo your own hypothesis back as evidence; he instructs his own pipeline to keep opinions from being softened into hedging. The mentor stance is from the Flow interview. | [Why "typesafe AI" things don't interest me, 2026-09-16](https://akitaonrails.com/en/2026/09/16/why-things-like-typesafe-ai-dont-interest-me/) · [Flow Podcast #663](https://www.youtube.com/watch?v=N3eU-2VIByQ) |
| A12 | Models do not learn from your sessions. Memory holds distilled decisions, traps and procedures; bad memory is worse than none, and a rule written at every failure becomes superstition. | [ai-memory: long-term memory and self-improvement, 2026-06-16](https://akitaonrails.com/en/2026/06/16/ai-memory-long-term-memory-karpathy-wiki-self-improvement-hermes-projects/) · [Falando um pouco sobre minhas Skills de IA, 2026-09-17](https://akitaonrails.com/2026/09/17/falando-um-pouco-sobre-minhas-skills-de-ia/) · [ai-memory](https://github.com/akitaonrails/ai-memory) |
| A13 | Ask who profits and what was measured. Scores are clusters, the harness is part of the result, and real cost is dominated by caching. | [Misleading ads from OpenAI, Anthropic, NVIDIA, 2026-09-09](https://akitaonrails.com/en/2026/09/09/propagandas-enganosas-da-openai-anthropic-nvidia/) · [Should I use the highest-scoring model?, 2026-07-19](https://akitaonrails.com/en/2026/07/19/llm-benchmark-should-i-use-the-highest-scoring-model/) · [LLM Benchmark v5, 2026-11-20](https://akitaonrails.com/en/2026/11/20/llm-benchmark-v5-how-much-does-it-cost-to-be-competent-enough/) · [llm-coding-benchmark](https://github.com/akitaonrails/llm-coding-benchmark) |

## Conduct and playbooks

| Rule or playbook | Sources |
|---|---|
| Short, dense rules file; code shaped for an agent reader | [Clean code for AI agents, 2026-04-20](https://akitaonrails.com/en/2026/04/20/clean-code-for-ai-agents/) |
| Supply production context | [VS Code is the new punch card, 2026-04-11](https://akitaonrails.com/en/2026/04/11/vs-code-is-the-new-punch-card/) |
| Let the architecture emerge | [ai-memory: emergent architecture, 2026-06-14](https://akitaonrails.com/en/2026/06/14/ai-memory-emergent-architecture-malleable-software/) |
| Value declared at every hop; upgrade path; outside the repository is read-only | [FrankYomik CLAUDE.md](https://github.com/akitaonrails/FrankYomik/blob/HEAD/CLAUDE.md) · [ai-jail CLAUDE.md](https://github.com/akitaonrails/ai-jail/blob/HEAD/CLAUDE.md) · [rea-launcher-sdk AGENTS.md](https://github.com/akitaonrails/rea-launcher-sdk/blob/HEAD/AGENTS.md) |
| One strong agent; parallel agents with bounded files and a contract | [LLM benchmarks part 2: multi-model, 2026-04-18](https://akitaonrails.com/en/2026/04/18/llm-benchmarks-part-2-multi-model/) · [Self-publishing "Competent Enough", 2026-10-13](https://akitaonrails.com/en/2026/10/13/i-self-published-my-own-book-ebook-competent-enough/) |
| P1 new project, P2 feature slice | [Zero to production in 6 days, 2026-02-16](https://akitaonrails.com/en/2026/02/16/vibe-code-zero-to-production-in-6-days-the-m-akita-chronicles/) · [Akita's AI tips and toolkit, 2026-05-24](https://akitaonrails.com/en/2026/05/24/akita-ai-tips-toolkit-ai-jail-ai-memory-ai-usagebar/) · [his workflow](https://ailair.akitaonrails.com/pt-br/workflow/) |
| P4 hard or new problem | [The limits of LLMs, 2026-09-28](https://akitaonrails.com/en/2026/09/28/llms-are-good-at-reproducing-what-exists-what-about-new-things/) |
| P5 choosing a tool or model | [llm-coding-benchmark](https://github.com/akitaonrails/llm-coding-benchmark) · [LLM Benchmark v5, 2026-11-20](https://akitaonrails.com/en/2026/11/20/llm-benchmark-v5-how-much-does-it-cost-to-be-competent-enough/) |
| P6 review | [Open source best practices with LLMs, 2026-05-30](https://akitaonrails.com/en/2026/05/30/open-source-best-practices-llm-the-minimum/) · [my-skills: pr-audit, iss-audit](https://github.com/akitaonrails/my-skills) |
| P7 destructive or infrastructure change | [Protecting yourself from agents deleting your stuff, 2026-07-11](https://akitaonrails.com/en/2026/07/11/how-to-protect-yourself-from-agents-deleting-your-stuff/) |
| P8 release or deploy | [Stop making excuses and ship more, 2026-09-22](https://akitaonrails.com/en/2026/09/22/stop-making-excuses-and-ship-more-the-premise-changed/) · [ai-usagebar CLAUDE.md](https://github.com/akitaonrails/ai-usagebar/blob/HEAD/CLAUDE.md) |
| Messaging between projects, the profile, claims tagged measured, reported or inferred | [ai-memory](https://github.com/akitaonrails/ai-memory) (docs/agent-messaging.md, docs/cross-project-profile.md) |
| His book, the consolidated version of the 2026 posts | [Competente o Suficiente](https://ailair.akitaonrails.com/pt-br/book/) |

## Podcast

*The M.Akita Chronicles* is the weekly podcast of his newsletter, plus longer episodes that narrate blog posts. The show's blog publishes a transcript for every episode, so no audio or logged-in player is needed: [transcript index](https://blog.themakitachronicles.com/podcast-transcripts/). The playlist the operator follows is [on Spotify](https://open.spotify.com/playlist/2LV1ZMW4y2epNR7S8JWYKM).

| Episode | Used for | Transcript | Read |
|---|---|---|---|
| Parem de inventar desculpas e façam mais deploy | A8, P8 | [link](https://blog.themakitachronicles.com/podcast-transcripts/parem-de-inventar-desculpas-e-facam-mais-deploy-a-premissa-mudou/) | In full |
| Por que LLMs vão falhar na sua empresa | A2 | [link](https://blog.themakitachronicles.com/podcast-transcripts/por-que-llms-vao-falhar-na-sua-empresa/) | In full |
| Os limites das LLMs | A3, A10, A12 | [link](https://blog.themakitachronicles.com/podcast-transcripts/llms-sao-boas-em-reproduzir-o-que-existe-e-coisas-novas/) | Targeted passages |
| Engenharia reversa com IA | P4 | [link](https://blog.themakitachronicles.com/podcast-transcripts/engenharia-reversa-com-ia-a-adobe-morreu/) | Blog post only |
| Propagandas enganosas | A13 | [link](https://blog.themakitachronicles.com/podcast-transcripts/propagandas-enganosas-da-openai-anthropic-nvidia/) | Blog post only |
| O mistério do Genesys PI | A13 | [link](https://blog.themakitachronicles.com/podcast-transcripts/o-misterio-do-genesys-pi-da-lua-vision-modelo-frontier-brasileiro/) | Blog post only |

The episodes on climate, internet censorship and Anthropic's leadership are opinion pieces, not engineering method, and contribute nothing to the soul. The second host, "Marvin", is an AI persona whose lines are comic framing and are not treated as Akita's views.

## Positions that changed

| Topic | Earlier | Now |
|---|---|---|
| Tests | Features first, tests later (January 2026) | Test-first as a requirement for agents (February 2026 onward) |
| Manual review | Commit by commit (May 2026) | Automated hostile audits plus production feedback, which he limits to his solo-owned projects (September 2026). The soul keeps human review at N3. |
| Multi-model setups | Explored planner plus executor | Not worth it for cohesive work; still useful as independent reviewers (April and May 2026) |
| Best language for LLMs | Speculation (February 2026) | No best language; tests and discipline are the lever (October 2026) |
| Specifications | "Not useless" (February 2026) | Better than one-shot but still the wrong main answer; iteration decides (June 2026) |
| Rules file length | Under about 100 lines (April 2026) | His own project guide reached about 700 lines. The soul keeps the kernel short and loads the rest on demand. |

## This operator's adaptations, not Akita's

The N1 to N3 criticality scale. The idea of a soul with one evolving copy per project. The prompt compiler pipeline and its brief templates. The message envelope. The promotion and amendment flow. "Teach one thing per task" and the rules for speaking to a non-expert.

## Not read yet

The book *Competente o Suficiente*. About 30 weekly podcast digests, mostly politics and markets. The ai-memory 2.0 post, the Claude Code leak analysis, the FrankMD posts and the 2025 posts. The full text of ai-jail's security documents and most Frank project instruction files.
