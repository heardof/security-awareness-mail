# security-awareness-mail

内部授权钓鱼演练素材生成 Skill。用于生成“像真实通知”的邮件、零采集落地页、纯文本版本，并提供版式、发件人身份与合规自检。

> 仅限企业书面授权的内部安全演练。仓库默认私有；请勿用于未授权测试、真实 credential 收集或冒充真实机构。

## 能力

- **主题**：职场热点、财务 / HR / IT / 行政事务、旅游 / 酒店 / 门票、会员促销、课程 / 活动。
- **发件人身份**：内部职能、外部旅行社、外部酒店 / 景区 / 票务、外部零售 / 课程 / 活动、合作方。
- **版式 DNA**：8 个维度控制页头、标题、开场、明细、CTA、页脚、配色、密度，避免整批邮件同一张脸。
- **点击诱饵**：预约通知式、状态 + 截止 + 损失感 + 单一动作，而不是只做品牌海报。
- **零采集**：落地页不含表单提交、网络请求、存储或密码回传。
- **自检脚本**：
  - `scripts/qa_check.py`：静态合规检查（email / landing / password）。
  - `scripts/layout_check.py`：版式 DNA 与骨架相似度检查。
  - `scripts/envelope_check.py`：发件人身份、称呼、页脚多样性检查。
  - `scripts/render_preview.mjs`：Playwright 预览与 CTA 点击测试。

## 目录

```text
SKILL.md
assets/            校准样张，不是可复制模板
references/        版式、身份、主题、真实感规则
scripts/           生成、检查、预览脚本
```

## 快速使用

```bash
# 单封邮件 / 落地页合规检查
python3 scripts/qa_check.py --kind email 邮件.html
python3 scripts/qa_check.py --kind landing 落地页.html

# 同批版式多样性
python3 scripts/layout_check.py --batch 邮件01.html 邮件02.html 邮件03.html

# 同批发件人身份 / 称呼 / 页脚多样性
python3 scripts/envelope_check.py --batch 邮件01.html 邮件02.html 邮件03.html

# 预览与 CTA 点击测试
PLAYWRIGHT_BROWSERS_PATH=/home/user/.cache/ms-playwright \
node scripts/render_preview.mjs --page 邮件.html --out 预览.png --link-test
```

## 安全边界

- 只用于企业内部书面授权的安全 awareness 演练。
- 不代发邮件、不导入通讯录、不提供收信 / 回传 / 规避邮件网关能力。
- 不使用真实企业、政府机关、银行、运营商、平台、品牌、域名、客服电话。
- 外部机构名称必须虚构；如与实际机构重名，请立即替换。
- 落地页零采集：不提交、不存储、不读取输入值、不发外部请求。
- 密码页只作为零采集校准样张，不接收、不回传任何密码。

## 许可

私有仓库，未附带开源许可证。未经作者书面许可，不得公开分发或用于商业演练。
