# 中国连锁药房 O2O 高管分析平台 · Streamlit 版

这是一个适合部署到 Streamlit Community Cloud 的纯 Python 版本。它保留了原项目里最重要的能力：

- 8 家上市连锁药房样本
- 2020FY-2024FY + 2024H1 + 2025H1 静态历史库
- 行业驾驶舱
- 公司深度页
- 跨公司对标
- O2O 专题
- AI 洞察

## 本地运行

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## 部署到 Streamlit Community Cloud

1. 把这个新项目单独推到一个 GitHub 仓库
2. 打开 Streamlit Community Cloud
3. 选择该仓库
4. Main file path 填：

```text
streamlit_app.py
```

## OpenAI 配置

如果你想启用 OpenAI 增强建议，在 Streamlit Cloud 的 `Secrets` 里填：

```toml
OPENAI_API_KEY="your_key"
OPENAI_MODEL="gpt-5-mini"
```

不配置也可以，系统会自动退回规则型建议。
