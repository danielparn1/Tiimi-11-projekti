
from flask import Flask, request, render_template, session, redirect, url_for
from database import create_database, save_user, check_user, save_workout, show_workout, delete_workout
import secrets
from dotenv import load_dotenv
import os
from datetime import date, timedelta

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
            sahkoposti = sahkoposti,
            virhe = "Salasanat eivät täsmää!")
        onnistui = save_user(kayttajatunnus, sahkoposti, salasana)
        if not onnistui:
            return render_template('rekisterointi.html',
            kayttajatunnus = kayttajatunnus,
            sahkoposti = sahkoposti,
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
            return redirect(url_for('treenin_lisaaminen'))

@app.route('/treenin_lisays', methods = ['GET', 'POST'])
def treenin_lisaaminen():
#Tarkistaa onko käyttäjä kirjautuneena
    if "user_id" not in session:
        return redirect(url_for('kirjautuminen'))
    if request.method == 'GET':
        return render_template('treenin_lisays.html')
    else:
        paivamaara = request.form["paivamaara"]
        treenityyppi = request.form["treenityyppi"]
        kesto = request.form["kesto"]
        kuvaus = request.form["kuvaus"]
        keskisyke = request.form["keskisyke"]
        maksimisyke = request.form["maksimisyke"]
        user_id = session["user_id"]
        tallennus = save_workout(user_id, paivamaara, treenityyppi, kesto, kuvaus, keskisyke, maksimisyke)
        if not tallennus:
            return render_template('treenin_lisays.html',
            virhe = True)
        else:
            return redirect(url_for('treenit'))

@app.route('/treenit', methods = ['GET'])
def treenit():
    if "user_id" not in session:
        return redirect(url_for('kirjautuminen'))
    user_id = session["user_id"]
    treenit = show_workout(user_id)
    return render_template('treenit.html',
    treenit = treenit)

@app.route('/treenit/<int:treeni_id>/poista', methods = ['POST'])
def poista_treeni(treeni_id):
    if "user_id" not in session:
        return redirect(url_for('kirjautuminen'))
    user_id = session["user_id"]
    delete_workout(treeni_id, user_id)
    return redirect(url_for('treenit'))

@app.route('/ruokapvk', methods = ['GET'])
def ruokapvk():
    if "user_id" not in session:
        return redirect(url_for('kirjautuminen'))
    return render_template('ruokapvk.html')

@app.route('/viikko')
def viikkotreenit():
    if "user_id" not in session:
        return redirect(url_for('kirjautuminen'))
    user_id = session["user_id"]
    treenit = show_workout(user_id)
    tanaan = date.today()
    #laskee kuluvan viikon maanantain
    alku = tanaan-timedelta(days=tanaan.weekday())
    #muuntaa päivämäärän tekstimuotoon
    alku_teksti = alku.isoformat()
    #laskee kuluvan viikon sunnuntain
    loppu = alku+timedelta(days=6)
    loppu_teksti = loppu.isoformat()
    viikko = tanaan.isocalendar()[1]
    viikon_treenit = []
    for treeni in treenit:
        if alku_teksti <= treeni["paivamaara"] and loppu_teksti >= treeni["paivamaara"]:
            viikon_treenit.append(treeni)
    minuutit = sum(treeni["kesto"] for treeni in viikon_treenit)
    treeneja = len(viikon_treenit)
    paivien_nimet = ["Ma", "Ti", "Ke", "To", "Pe", "La", "Su"]
    paivat = []
    for numero, paiva in enumerate(paivien_nimet):
        paivan_paivamaara = alku + timedelta(days=numero)
        paivan_minuutit = 0
        for treeni in viikon_treenit:
            if paivan_paivamaara.isoformat() == treeni["paivamaara"]:
                paivan_minuutit += treeni["kesto"]
        paivat.append({"nimi": paiva, "korkeus": paivan_minuutit})
    maksimi = max(paiva["korkeus"] for paiva in paivat)
    if maksimi > 0:
        for paiva in paivat:
            paiva["korkeus"] = paiva["korkeus"] / maksimi * 100
    else:
        for paiva in paivat:
            paiva["korkeus"] = 0
    return render_template('viikko.html',
    viikko_nro=viikko,
    alku=alku,
    loppu=loppu,
    minuutit=minuutit,
    treeneja=treeneja,
    paivat=paivat,
    viikon_treenit=viikon_treenit)

@app.route('/index', methods = ['GET'])
def etusivu():
    return render_template('index.html')

@app.route('/uloskirjautuminen')
def kirjaudu_ulos():
    session.clear()
    return redirect(url_for('kirjautuminen'))








if __name__ == "__main__":
    app.run(debug=True)

        