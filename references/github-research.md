# GitHub 参考检索

需要新版式、Outlook 兼容写法、深色模式处理时，先找成熟开源邮件模板作参考，再重写成本 Skill 的零采集版本。

## 检索方式

用 `general_search`，加 `site:github.com`：

```text
site:github.com responsive html email template
site:github.com transactional email templates
site:github.com email template outlook dark mode
site:github.com html email button bulletproof
site:github.com security awareness email template
```

找到仓库后，优先跑元信息检查：

```bash
python3 scripts/github_probe.py owner/repo owner/repo2
```

返回 license、stars、pushed_at、archived。若 GitHub API 返回 403（共享出口限流），改用 `web_fetch` 读 README、LICENSE、模板目录；不要凭搜索结果摘要判断。

## 可参考的仓库类型

| 类型 | 用途 | 代表仓库（以仓库 LICENSE 为准） |
|---|---|---|
| 响应式邮件模板 | 600px 栅格、按钮、移动端 | `leemunroe/responsive-html-email-template` |
| 事务型邮件集合 | 告警、账单、发票、通知版式 | `mailgun/transactional-email-templates` |
| Outlook 兼容栅格 | MSO 条件注释、列布局 | `emailmonday/Cerberus` |
| 邮件模板集合 | 多种通知版式 | `ActiveCampaign/postmark-templates` |

只借结构、兼容写法和排版思路，不直接复制整封邮件、品牌 Logo、文案或图片。

## 元信息判断

- `license` 为 MIT / Apache-2.0 / CC0 / BSD 才可借鉴；`NOASSERTION` 或无 LICENSE 不用。
- `pushed_at` 超过 18 个月未更新，视为低维护，只作写法参考。
- `archived: true` 不再作为主参考。
- stars 只作热度参考，不作为质量证明。

## 评估清单

- [ ] LICENSE 允许修改与商用（MIT / Apache-2.0 / CC0 等）
- [ ] 最近一年有提交，不是弃坑项目
- [ ] 模板不含追踪像素、外链统计、订阅退订系统
- [ ] 不含凭据采集、发信脚本、收信后台、免杀或规避检测代码
- [ ] 不包含真实企业 Logo、真实域名、真实客户数据
- [ ] 能脱离框架单独打开，不依赖特定 ESP 的模板变量

## 明确不用

- 任何钓鱼工具包、凭据采集页、SMTP 群发器、收信后台、免杀/绕过网关项目。
- 任何带 `{{.URL}}`、`{{.Tracker}}`、`{{.Email}}` 等 ESP 变量的模板，除非全部替换成静态内容。
- 任何要求接入第三方跟踪、像素、短链统计的模板。

## 借鉴后的改造

1. 把变量全部换成静态文案。
2. 把外部资源换成本地纯 CSS / 内联 SVG。
3. 把真实品牌换成通用部门名或明确标注的虚构商家名；外部身份不得使用真实品牌、域名或客服电话。
4. 把营销式大按钮改成事务型单按钮。
5. 用 `scripts/qa_check.py` 再跑一遍。

## 找不到合适仓库时

不要硬套。回到 `references/design-patterns.md` 的版式词汇和 `references/layout-variation.md` 的 DNA，从零写 600px table 布局，反而更干净。
