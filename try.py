import streamlit as st
import pandas as pd

# 1. 页面基本设置
st.set_page_config(page_title="T20 财务穿透监管平台 (动态引擎版)", layout="wide")

st.title("📊 T20 财务穿透监管系统 - 动态穿透引擎")
st.markdown("👤 **当前登录：** 集团高级审计员 Fiona | **接入模式：** 实时接口动态模拟")
st.markdown("---")

# 2. 侧边栏：模拟底层数据抓取控制台 (替代静态写死的数据)
st.sidebar.title("⚙️ 底层数据源模拟器")
st.sidebar.info("请拖动下方滑块，模拟业务底层数据发生变动。观察右侧大屏如何做到**“毫秒级风险捕捉”**。")

st.sidebar.markdown("### 🏢 华北重工 (A子公司)")
a_debt = st.sidebar.slider("资产负债率 (T10接口)", 0.0, 100.0, 82.1, step=0.1)
a_overdue = st.sidebar.slider("账款逾期天数 (T15接口)", 0, 90, 30)
a_anomaly = st.sidebar.number_input("违规资金异动 (T06接口) - A", 0, 10, 1)

st.sidebar.markdown("### 🏢 华南科技 (B子公司)")
b_debt = st.sidebar.slider("资产负债率 (T10接口) ", 0.0, 100.0, 45.0, step=0.1)
b_overdue = st.sidebar.slider("账款逾期天数 (T15接口) ", 0, 90, 0)
b_anomaly = st.sidebar.number_input("违规资金异动 (T06接口) - B", 0, 10, 0)

st.sidebar.markdown("### 🏢 华东基建 (C子公司)")
c_debt = st.sidebar.slider("资产负债率 (T10接口)  ", 0.0, 100.0, 74.8, step=0.1)
c_overdue = st.sidebar.slider("账款逾期天数 (T15接口)  ", 0, 90, 0)
c_anomaly = st.sidebar.number_input("违规资金异动 (T06接口) - C", 0, 10, 0)

# 3. 核心风控引擎逻辑：把你的审计规则变成代码
def assess_risk(debt, overdue, anomaly):
    if debt >= 75.0 or anomaly >= 1:
        return "🔴 立即启动穿透核查"
    elif debt >= 70.0 or overdue >= 15:
        return "🟡 持续重点监测"
    else:
        return "🟢 正常"

def format_debt(debt):
    return f"🔴 高危 ({debt}%)" if debt >= 75 else (f"🟡 关注 ({debt}%)" if debt >= 70 else f"🟢 安全 ({debt}%)")

def format_overdue(od):
    return f"🔴 严重逾期 ({od}天)" if od >= 30 else (f"🟡 关注 (逾期{od}天)" if od >= 15 else "🟢 良好 (无逾期)")

def format_anomaly(an):
    return f"🔴 发现 {an} 笔异动" if an > 0 else "🟢 无异常"

# 把三个公司的数据打包
data = [
    {"机构名称": "华北重工 (A子公司)", "资产负债": a_debt, "逾期": a_overdue, "异动": a_anomaly},
    {"机构名称": "华南科技 (B子公司)", "资产负债": b_debt, "逾期": b_overdue, "异动": b_anomaly},
    {"机构名称": "华东基建 (C子公司)", "资产负债": c_debt, "逾期": c_overdue, "异动": c_anomaly},
]

# 动态计算全局统计数据
total_anomalies = sum([d["异动"] for d in data])
high_risk_count = sum([1 for d in data if assess_risk(d["资产负债"], d["逾期"], d["异动"]) == "🔴 立即启动穿透核查"])
avg_debt = sum([d["资产负债"] for d in data]) / len(data)

# 4. 顶部全局概览卡片 (随底层数据动态刷新)
st.subheader("📌 全局财务风险动态概览")
col1, col2, col3, col4 = st.columns(4)

col1.metric("全集团平均资产负债率", f"{avg_debt:.1f}%", f"{avg_debt - 65:.1f}% 较标准线", delta_color="inverse" if avg_debt > 70 else "normal")
col2.metric("当前最高逾期天数", f"{max([d['逾期'] for d in data])} 天", "系统实时更新")
col3.metric("今日发现资金异动", f"{total_anomalies} 笔", "🔴 需立即核查" if total_anomalies > 0 else "🟢 安全", delta_color="inverse" if total_anomalies>0 else "normal")
col4.metric("触碰高危红线企业", f"{high_risk_count} 家", "🔴 已派单至T29" if high_risk_count > 0 else "🟢 暂无", delta_color="inverse" if high_risk_count>0 else "normal")

st.markdown("---")

# 5. 动态红绿灯矩阵表格
st.subheader("🚦 重点监测企业风险红绿灯矩阵")

# 将数据转化为漂亮的表格展示
df_display = pd.DataFrame([
    {
        "组织机构名称": d["机构名称"],
        "资产负债状况 (T10接口)": format_debt(d["资产负债"]),
        "账款拖欠情况 (T15接口)": format_overdue(d["逾期"]),
        "违规担保/拆借 (T06接口)": format_anomaly(d["异动"]),
        "系统综合穿透评级": assess_risk(d["资产负债"], d["逾期"], d["异动"])
    }
    for d in data
])

# 渲染表格
st.dataframe(df_display, use_container_width=True)

# 6. 联动 T29 的自动化预警闭环提示
st.markdown("---")
if high_risk_count > 0:
    st.error(f"🚨 **T28监督模型自动触发：** 监测到 {high_risk_count} 家下属企业处于高危红灯状态！\n\n系统已自动打包相关审计底稿及凭证，并推送到 **T29 核查整改协同系统**，自动派单程序已启动。")
else:
    st.success("✅ **T28监督模型自动触发：** 当前全域数据穿透扫描正常，各项指标均在安全阈值内，未触发强制派单机制。")