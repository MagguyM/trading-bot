import asyncio
import httpx
from datetime import datetime
import pytz

TELEGRAM_TOKEN = "8660891907:AAE2JDw2r-iMmd_n-KyDTK-o2JOnx2NS4RQ"
TWELVE_DATA_KEY = "66f8be2e31354e35a70ca0946a213bca"
CHAT_ID = 6371862901
PARIS = pytz.timezone('Europe/Paris')

TRADING_HOURS = [(9,0,11,30), (14,0,18,0)]

async def check():
    now = datetime.now(PARIS)
    mins = now.hour * 60 + now.minute
    
    trading = False
    for s_h, s_m, e_h, e_m in TRADING_HOURS:
        if s_h*60+s_m <= mins <= e_h*60+e_m:
            trading = True
            break
    
    if not trading:
        print(f"[{now.strftime('%H:%M')}] Hors horaires")
        return
    
    print(f"[{now.strftime('%H:%M')}] Verification...")
    
    async with httpx.AsyncClient() as c:
        xau = float((await c.get(f"https://api.twelvedata.com/price?symbol=XAU/USD&apikey={TWELVE_DATA_KEY}")).json().get("price",0))
        btc = float((await c.get(f"https://api.twelvedata.com/price?symbol=BTC/USD&apikey={TWELVE_DATA_KEY}")).json().get("price",0))
        nas = float((await c.get(f"https://api.twelvedata.com/price?symbol=QQQ&apikey={TWELVE_DATA_KEY}")).json().get("price",0))*41.2
        eth = float((await c.get(f"https://api.twelvedata.com/price?symbol=ETH/USD&apikey={TWELVE_DATA_KEY}")).json().get("price",0))
        
        xau_r = float((await c.get(f"https://api.twelvedata.com/rsi?symbol=XAU/USD&interval=5min&apikey={TWELVE_DATA_KEY}&outputsize=1")).json().get("values",[{"rsi":50}])[0]["rsi"])
        btc_r = float((await c.get(f"https://api.twelvedata.com/rsi?symbol=BTC/USD&interval=5min&apikey={TWELVE_DATA_KEY}&outputsize=1")).json().get("values",[{"rsi":50}])[0]["rsi"])
        nas_r = float((await c.get(f"https://api.twelvedata.com/rsi?symbol=QQQ&interval=5min&apikey={TWELVE_DATA_KEY}&outputsize=1")).json().get("values",[{"rsi":50}])[0]["rsi"])
        eth_r = float((await c.get(f"https://api.twelvedata.com/rsi?symbol=ETH/USD&interval=5min&apikey={TWELVE_DATA_KEY}&outputsize=1")).json().get("values",[{"rsi":50}])[0]["rsi"])
        
        for n,p,r in [("XAU",xau,xau_r),("BTC",btc,btc_r),("NASDAQ",nas,nas_r),("ETH",eth,eth_r)]:
            if r < 35:
                sl = round(p*0.995,2)
                tp1,tp2,tp3 = round(p*1.005,2), round(p*1.01,2), round(p*1.015,2)
                msg = f"{n} ACHAT\n${p:,.2f} | RSI {r:.0f}\nPE ${p:,.2f}\nSL ${sl:,.2f}\nTP ${tp1:,.2f} / ${tp2:,.2f} / ${tp3:,.2f}"
                await c.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",json={"chat_id":CHAT_ID,"text":msg})
                print(f"Signal ACHAT {n}")
            elif r > 65:
                sl = round(p*1.005,2)
                tp1,tp2,tp3 = round(p*0.995,2), round(p*0.99,2), round(p*0.985,2)
                msg = f"{n} VENTE\n${p:,.2f} | RSI {r:.0f}\nPE ${p:,.2f}\nSL ${sl:,.2f}\nTP ${tp1:,.2f} / ${tp2:,.2f} / ${tp3:,.2f}"
                await c.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",json={"chat_id":CHAT_ID,"text":msg})
                print(f"Signal VENTE {n}")

async def main():
    print("Bot demarre!")
    while True:
        try:
            await check()
        except Exception as e:
            print(f"Erreur: {e}")
        await asyncio.sleep(300)

if __name__ == "__main__":
    asyncio.run(main())
