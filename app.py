
from flask import Flask, request, render_template
from database import create_database, save_user

#Luodaan Flask-sovellus ja annetaan sille toimiva kansiorakenne
app=Flask(__name__, template_folder=".", static_folder="css", static_url_path="/css")

#Luodaan tietokanta kuten database.py-tiedostossa
create_database()

#Määritellään Flask-reitti oikealle sivulle
@app.route('/rekisterointi', methods=['GET', 'POST'])
#Luodaan funktio, joka käsittelee selaimen pyyntöjä
def rekisterointi():
    if request.method=='GET':
        return render_template('rekisterointi.html')
    else:
        kayttajatunnus=request.form["kayttajatunnus"]
        sahkoposti=request.form["sahkoposti"]
        salasana=request.form["salasana"]
        salasana2=request.form["salasana2"]
        #Verrataan käyttäjän antamia salasanoja toisiinsa
        if salasana!=salasana2:
            #Jos salasanat ei täsmää, käyttäjä saa virheilmoituksen
            return render_template('rekisterointi.html', 
            kayttajatunnus=kayttajatunnus,
            virhe="Salasanat eivät täsmää!")
        onnistui=save_user(kayttajatunnus, sahkoposti, salasana)
        if not onnistui:
            return render_template('rekisterointi.html',
            kayttajatunnus=kayttajatunnus,
            virhe="Käyttäjätunnus tai sähköposti on jo rekisteröity!")
        else:
            return render_template('rekisterointi.html',
            onnistuminen=True)


if __name__ == "__main__":
    app.run(debug=True)

        