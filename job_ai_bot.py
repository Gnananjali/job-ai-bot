import requests
import pandas as pd
import schedule
import time
import os
import smtplib
from bs4 import BeautifulSoup
from email.mime.text import MIMEText


EMAIL = os.getenv("EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")


def fetch_jobs():

    jobs = []

    url = "https://internshala.com/internships/software-development-internship/"
    soup = BeautifulSoup(requests.get(url).text, "html.parser")

    cards = soup.find_all("div", class_="individual_internship")[:5]

    for card in cards:
        try:
            company = card.find("p", class_="company_name").text.strip()
            role = card.find("h3").text.strip()
            location = card.find("a", class_="location_link").text.strip()
            link = "https://internshala.com" + card.find("a")["href"]

            jobs.append([company, role, location, link])
        except:
            continue

    return jobs


def send_email():

    jobs = fetch_jobs()

    df = pd.DataFrame(jobs, columns=[
        "Company",
        "Role",
        "Location",
        "Apply Link"
    ])

    html = df.to_html(index=False)

    msg = MIMEText(html, "html")
    msg["Subject"] = "Daily Job Report"
    msg["From"] = EMAIL
    msg["To"] = EMAIL

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL, APP_PASSWORD)
        server.send_message(msg)

    print("Email Sent")


schedule.every().day.at("09:00").do(send_email)

while True:
    schedule.run_pending()
    time.sleep(60)
