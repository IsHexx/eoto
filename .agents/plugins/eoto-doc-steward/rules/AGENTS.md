# eoto 文档与术语治理规则

在 `eoto` 仓库中创建或修改任何 Markdown 文档时，所有 Agent 必须遵守以下规定：

1. **中文文件命名与客观措辞**：除 `README.md`、`AGENTS.md`、`SKILL.md` 等约定俗成的英文文件名外，所有业务与规范文档的文件名统一使用中文。正文默认使用中文，专业术语按习惯正常保留英文。统一使用标准的互联网产品与架构术语，严禁使用比喻、拟人表达、黑话、情绪化修饰词、空泛修辞与不必要的双引号（正反例见 `docs/standards/文档写作规范.md`）。
2. **先查术语表**：编写文档前，查阅 `docs/standards/统一术语表.md`，统一使用标准术语（如 `eoto Core`、`eoto Link`、`eoto Sales`、`eoto Flow`、`eoto Cash`、`eoto Studio`、`企业微信`、`人工确认`）。
3. **严守 ASD-STE100 规范**：遵守 `docs/standards/文档写作规范.md`。正文中绝对禁止分号（`;` 与 `；`），优先主动语态与短句，每段不超过 6 句话，高危约束必须前置命令或条件。
4. **自动校验与显式审查**：编写或修改文档后，运行 `python3 .agents/plugins/eoto-doc-steward/skills/eoto-ste-writing/scripts/check_docs.py` 验证通过。只有在项目负责人明确要求时，才调用 `eoto-doc-steward` 子 Agent 审查。
5. **文档分级**：`docs/research/` 下的探索级文档允许在引用块中保留客户原话，校验脚本将术语别名问题降级为警告。其他文档均为规范级文档。
