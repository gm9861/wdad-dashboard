# WDAD 实时监控看板

🛡️ WDAD (我的刀盾) 实时行情、资金流向监控看板

## 功能

- 💰 价格与涨跌（24h/1h/4h/5m）
- 📊 市值、流动性、持仓地址、交易量
- 💸 资金流向（买入/卖出 SOL 估算）
- 🧠 市场情绪分析
- 🐕 @whatthedogdoins 官方推文监控
- 🔴 大额卖出地址追踪

## 数据来源

- 价格数据：OKX Web3 API (onchainos)
- 资金流向：基于 K 线成交量估算
- 推文数据：Browser Relay（需要 Chrome 扩展）

## 本地运行

```bash
# 启动 HTTP 服务
cd wdad-dashboard
python3 -m http.server 8888

# 打开浏览器访问
# http://localhost:8888
```

## 自动数据更新

```bash
# 添加 cron 任务（每分钟更新数据）
*/1 * * * * python3 /path/to/wdad-dashboard/scripts/fetch_wdad.py
```

## 技术栈

- HTML/CSS/JavaScript（原生）
- OKX onchainos API
- Python 数据抓取脚本

## 合约地址

- WDAD (Solana): `6iA73gWCKkLWKbVr8rgibV57MMRxzsaqS9cWpgKBpump`

---

⚠️ 本项目仅供参考，不构成投资建议。
