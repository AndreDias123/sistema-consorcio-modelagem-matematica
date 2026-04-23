from flask import Flask, render_template, request, redirect, url_for, session
from services.modelo_matematico import calcular_modelo

app = Flask(__name__)
app.secret_key = "consorcio-modelagem-segura-2026"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/modelagem", methods=["GET", "POST"])
def modelagem():
    if request.method == "POST":
        dados = {
            "tipo_cliente": request.form["tipo_cliente"],
            "renda_mensal": float(request.form["renda_mensal"]),
            "valor_credito": float(request.form["valor_credito"]),
            "prazo": int(request.form["prazo"]),
            "taxa_admin_mensal": float(request.form["taxa_admin_mensal"]),
            "documentos_entregues": int(request.form["documentos_entregues"]),
            "documentos_totais": int(request.form["documentos_totais"]),
        }
        session["resultado_modelagem"] = calcular_modelo(**dados)
        return redirect(url_for("calculo"))

    return render_template("modelagem.html")


@app.route("/modelagem/calculo")
def calculo():
    resultado = session.get("resultado_modelagem")
    if not resultado:
        return redirect(url_for("modelagem"))
    return render_template("calculo.html", resultado=resultado)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
