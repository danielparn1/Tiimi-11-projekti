Vire on sovellus johon voit kirjata treenisi ja ruokailusi. Voit myös nähdä yhteenvedot viikosta.

Projektin käyttöönotto

Lataa projekti GitHubista omalle koneellesi:
https://github.com/danielparn1/Tiimi-11-projekti

Asenna tarvittavat kirjastot suorittamalla terminaalissa:
python -m pip install -r requirements.txt

Luo projektin juureen .env-tiedosto.

Luo oma salainen avain komennolla:

python -c "import secrets; print(secrets.token_hex(32))"

Lisää generoitu avain .env-tiedostoon:

SECRET_KEY=tähän oma avain

Käynnistä sovellus komennolla:
python app.py

Sovellus avautuu osoitteessa http://127.0.0.1:5000/index

Huomio: Älä lisää .env-tiedostoa GitHubiin tai jaa sen sisältämää salaista avainta.