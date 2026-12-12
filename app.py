
from flask import Flask, request, render_template, session, redirect, url_for
from database import create_database, save_user, check_user
import secrets
from dotenv import load_dotenv
import os

#Ladataan .env-tiedoston ympäristömuuttujat Pythonin käyttöön
load_dotenv()

#Luodaan Flask-sovellus ja annetaan sille toimiva kansiorakenne
app = Flask(__name__, template_folder=".", static_folder="css", static_url_path="/css")

#Haetaan istunnon salainen avain tiedostosta
app.secret_key = os.getenv("SECRET_KEY")

#Luodaan tietokanta kuten database.py-tiedostossa
create_database()

#Määritellään Flask-reitti oikealle sivulle
@app.route('/rekisterointi', methods = ['GET', 'POST'])
#Luodaan funktio, joka käsittelee selaimen pyyntöjä
def rekisterointi():
    if request.method == 'GET':
        return render_template('rekisterointi.html')
    else:
        kayttajatunnus = request.form["kayttajatunnus"]
        sahkoposti = request.form["sahkoposti"]
        salasana = request.form["salasana"]
        salasana2 = request.form["salasana2"]
        #Verrataan käyttäjän antamia salasanoja toisiinsa
        if salasana != salasana2:
            #Jos salasanat ei täsmää, käyttäjä saa virheilmoituksen
            return render_template('rekisterointi.html', 
            kayttajatunnus = kayttajatunnus,
            virhe = "Salasanat eivät täsmää!")
        onnistui = save_user(kayttajatunnus, sahkoposti, salasana)
        if not onnistui:
            return render_template('rekisterointi.html',
            kayttajatunnus = kayttajatunnus,
            virhe = "Käyttäjätunnus tai sähköposti on jo rekisteröity!")
        else:
            return render_template('rekisterointi.html',
            onnistuminen = True)

@app.route('/kirjaudu', methods = ['GET', 'POST'])
def kirjautuminen():
    if request.method == 'GET':
        return render_template('kirjaudu.html')
    else:
        kayttajatunnus = request.form["kayttajatunnus"]
        salasana = request.form["salasana"]
        onnistui = check_user(kayttajatunnus, salasana)
        if not onnistui:
            return render_template('kirjaudu.html',
            virhe = True)
        else:
            session["user_id"] = onnistui
            return redirect(url_for('etusivulle'))

@app.route('/index', methods = ['GET'])
def etusivulle():
    if "user_id" not in session:
        return redirect(url_for('kirjautuminen'))
    if request.method == 'GET':
        return render_template('index.html')

@app.route('/uloskirjautuminen')
def kirjaudu_ulos():
    session.clear()
    return redirect(url_for('kirjautuminen'))






if __name__ == "__main__":
    app.run(debug=True)

        