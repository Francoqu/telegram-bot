FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    nmap \
    gobuster \
    whois \
    dnsutils \
    curl \
    git \
    wget \
    && rm -rf /var/lib/apt/lists/*

# instalar subfinder
RUN wget https://github.com/projectdiscovery/subfinder/releases/latest/download/subfinder-linux-amd64.zip \
    && unzip subfinder-linux-amd64.zip \
    && mv subfinder /usr/bin/ \
    && rm subfinder-linux-amd64.zip

# wordlist
RUN mkdir /wordlists
RUN wget https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/common.txt -O /wordlists/common.txt

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["celery", "-A", "tasks", "worker", "--loglevel=info"]
