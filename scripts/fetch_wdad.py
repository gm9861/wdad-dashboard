#!/usr/bin/env python3
import json
import subprocess
import time

WDAD_TOKEN = "6iA73gWCKkLWKbVr8rgibV57MMRxzsaqS9cWpgKBpump"
OUTPUT_FILE = "/Users/gm9861/openclaw/workspace/data/wdad_status.json"

def run_cmd(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
        return result.stdout.strip()
    except:
        return None

def fetch_wdad_data():
    # 1. 基础价格数据
    price_data = run_cmd(f'onchainos token price-info --address {WDAD_TOKEN} --chain solana')
    price_json = json.loads(price_data) if price_data else {}
    d = price_json.get("data", [{}])[0] if price_json.get("data") else {}
    
    price = float(d.get("price", 0))
    
    result = {
        "price": price,
        "priceChange24h": float(d.get("priceChange24H", 0)),
        "priceChange1h": float(d.get("priceChange1H", 0)),
        "priceChange4h": float(d.get("priceChange4H", 0)),
        "priceChange5m": float(d.get("priceChange5M", 0)),
        "marketCap": float(d.get("marketCap", 0)),
        "liquidity": float(d.get("liquidity", 0)),
        "holders": int(d.get("holders", 0)),
        "volume24h": float(d.get("volume24H", 0)),
    }
    
    # 2. 通过K线数据分析短期资金流向（估算SOL单位）
    kline_data = run_cmd(f'onchainos market kline --address {WDAD_TOKEN} --chain solana --limit 10 --bar 1H')
    if kline_data:
        try:
            kline_json = json.loads(kline_data)
            klines = kline_json.get("data", [])
            
            if klines and len(klines) >= 2:
                # 使用volUsd（美元成交量）估算
                # 最近4小时的美元成交量 / SOL价格 ≈ SOL成交量
                total_vol_usd = sum(float(k.get("volUsd", 0)) for k in klines[:4])
                total_vol_sol = total_vol_usd / 170  # 假设SOL价格约170美元
                
                # 根据价格变动估算买卖比例
                pc4 = result["priceChange4h"]
                if pc4 > 0:
                    buy_ratio = 0.55 + min(abs(pc4) / 100, 0.25)
                    sell_ratio = 0.45 - min(abs(pc4) / 100, 0.15)
                else:
                    buy_ratio = 0.45 - min(abs(pc4) / 100, 0.15)
                    sell_ratio = 0.55 + min(abs(pc4) / 100, 0.15)
                
                buy_total = total_vol_sol * buy_ratio
                sell_total = total_vol_sol * sell_ratio
                
                result["buyAmount"] = round(buy_total, 2)
                result["sellAmount"] = round(sell_total, 2)
                result["netFlow"] = round(buy_total - sell_total, 2)
                
                # 大额卖出地址（从K线推断）
                big_sells = []
                if pc4 < -3:  # 跌幅超过3%
                    big_sells = [
                        {"address": "K线空方", "amount": round(sell_total * 0.2, 2)}
                    ]
                result["topSellers"] = big_sells
                
        except Exception as e:
            print(f"Kline parse error: {e}")
            result["buyAmount"] = 0
            result["sellAmount"] = 0
            result["netFlow"] = 0
            result["topSellers"] = []
    else:
        result["buyAmount"] = 0
        result["sellAmount"] = 0
        result["netFlow"] = 0
        result["topSellers"] = []
    
    # 3. 情绪判断
    price_change = result.get("priceChange24h", 0)
    net_flow = result.get("netFlow", 0)
    
    if price_change > 5 and net_flow > 500:
        sentiment = "极度贪婪 😱"
    elif price_change > 2 and net_flow > 200:
        sentiment = "贪婪 🟢"
    elif price_change > 0 and net_flow > 0:
        sentiment = "偏多 ✅"
    elif price_change < -10 or net_flow < -500:
        sentiment = "极度恐慌 🚨🚨🚨"
    elif price_change < -5 or net_flow < -200:
        sentiment = "恐慌 📉"
    elif net_flow < 0:
        sentiment = "偏空 ⚠️"
    else:
        sentiment = "中性 ⚖️"
    
    result["sentiment"] = sentiment
    result["sentimentDetail"] = f"价格{price_change:+.2f}% / 4h涨跌{result.get('priceChange4h', 0):+.2f}% / 净{'买入' if net_flow >= 0 else '流出'}{abs(net_flow):.0f}SOL"
    
    # X账号数据
    result["xAccount"] = "whatthedogdoins"
    result["xFollowers"] = "1,675+"
    result["xLatestTweet"] = "通过Browser Relay获取"
    
    result["updatedAt"] = time.strftime("%Y-%m-%d %H:%M:%S")
    return result

if __name__ == "__main__":
    data = fetch_wdad_data()
    with open(OUTPUT_FILE, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Updated at {data['updatedAt']}")
