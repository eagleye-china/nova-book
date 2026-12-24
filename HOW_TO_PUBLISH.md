# 🚀 How to Publish to PyPI (Trusted Publishing)

本项目已自动配置了 **OIDC Trusted Publishing**（免密安全发版）。
你不需要在 GitHub 里存任何密码（API Token），只需在 PyPI 网页端完成一次绑定:

1. 登录 PyPI，访问 [Publishing 设置页](https://pypi.org/manage/account/publishing/)。
2. 找到 **"Add a new pending publisher"** 并填写以下信息（请严格区分大小写）:
   - **PyPI Project Name**: `nova-book`
   - **Owner**: `eagleye-china`
   - **Repository name**: `nova-book`
   - **Workflow name**: `publish.yml`
   - **Environment name**: `pypi`
3. 点击保存。

完成上述配置后，在本地打上 Git Tag 并推送，或者直接在 GitHub Actions 页面手动触发，即可全自动发版:

```bash
git tag v0.1.0
git push origin v0.1.0
```

---

**现行状态（2026-12-24）**：OIDC Trusted Publishing 已生效，`nova-book 0.6.0` 已于 2026-12-24 02:28Z（北京 10:28）发布至 PyPI（`nova_book-0.6.0-py3-none-any.whl` 与 `.tar.gz`，未 yanked）。上文的绑定步骤保留为历史配置说明；后续发版由 CSA 打 tag 触发 `publish.yml`，小诺不代发布。
