#!/usr/bin/env python3
"""查看 GitHub Actions 下次运行时间"""

from datetime import datetime, timedelta
import pytz

def main():
    # 当前时间
    utc_now = datetime.now(pytz.UTC)
    stockholm_tz = pytz.timezone('Europe/Stockholm')
    stockholm_now = utc_now.astimezone(stockholm_tz)

    # Cron: '17 9 * * *' = 每天 09:17 UTC (对应 Stockholm 10:17)
    today_0917_utc = utc_now.replace(hour=9, minute=17, second=0, microsecond=0)
    if today_0917_utc <= utc_now:
        # 如果今天的时间已过，计算明天的
        next_run_utc = today_0917_utc + timedelta(days=1)
    else:
        next_run_utc = today_0917_utc

    next_run_stockholm = next_run_utc.astimezone(stockholm_tz)

    print("=" * 60)
    print("📅 GitHub Actions 下次运行时间")
    print("=" * 60)
    print(f"当前时间 (UTC):        {utc_now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"当前时间 (Stockholm):  {stockholm_now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print("-" * 60)
    print(f"下次运行 (UTC):        {next_run_utc.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"下次运行 (Stockholm):  {next_run_stockholm.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print("-" * 60)
    time_until = next_run_utc - utc_now
    hours = int(time_until.total_seconds() // 3600)
    minutes = int((time_until.total_seconds() % 3600) // 60)
    seconds = int(time_until.total_seconds() % 60)
    print(f"距离下次运行:          {hours} 小时 {minutes} 分钟 {seconds} 秒")
    print("=" * 60)
    print("\n💡 提示:")
    print("   - 查看运行历史: https://github.com/ake178178/SVT/actions")
    print("   - 手动触发运行: https://github.com/ake178178/SVT/actions/workflows/daily-news.yml")

if __name__ == "__main__":
    main()

