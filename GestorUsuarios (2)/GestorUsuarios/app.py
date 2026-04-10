from flask import Flask, render_template, request, redirect, flash, session, url_for
from database import conectar

app = Flask(__name__)
app.secret_key = "clave_super_segura"

# LOGIN 
@app.route('/')
def login():
    return render_template("login.html")

@app.route('/login', methods=['POST'])
def login_form():
    user = request.form['txtusuario']
    password = request.form['txtcontrasena']

    con = conectar()
    cursor = con.cursor()

    sql = "SELECT * FROM usuarios WHERE usuario = %s AND password = %s"
    cursor.execute(sql, (user, password))
    resultado = cursor.fetchone()

    if resultado:
        session['usuario'] = user
        session['rol'] = resultado[3]
        return redirect(url_for('index'))
    else:
        flash("Usuario o contraseña incorrecta", "danger")
        return redirect(url_for('login'))

# LOGOUT 
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

#  INdex
@app.route('/index')
def index():
    # validar sesión
    if 'usuario' not in session:
        return redirect(url_for('login'))

    con = conectar()
    cursor = con.cursor()

    #  usuarios
    cursor.execute("SELECT * FROM usuarios")
    lista = cursor.fetchall()

    # empleados
    cursor.execute("SELECT * FROM empleados")
    empleados = cursor.fetchall()

    empleados_calculados = []

    for e in empleados:
        empleados_calculados.append({
            "documento": e[1],
            "nombre": e[2],
            "apellido": e[3],
            "cargo": e[4],
            "salario_base": e[5],
            "horas": e[6],          
            "bonificacion": e[7],
            "salud": e[8],
            "pension": e[9],
            "salario_neto": e[10]
        })

    return render_template("index.html",lista=lista, empleados=empleados_calculados )
# GUARDAR USUARIOs
@app.route('/guardar_usuario', methods=['POST'])
def guardar_usuario():
    usuario = request.form['txtusuario']
    password = request.form['txtcontrasena']
    rol = request.form['txtrol']
    documento = request.form['txtdocumento']

    con = conectar()
    cursor = con.cursor()

    cursor.execute("SELECT * FROM usuarios WHERE documento=%s", (documento,))
    if cursor.fetchone():
        flash("Usuario ya existe", "warning")
    else:
        cursor.execute(
            "INSERT INTO usuarios (usuario,password,rol,documento) VALUES (%s,%s,%s,%s)",
            (usuario, password, rol, documento)
        )
        con.commit()
        flash("Usuario registrado", "success")

    return redirect(url_for('index'))

# guardar empleado
@app.route('/guardar_empleado', methods=['POST'])
def guardar_empleado():
    documento = request.form['txtdocumento']
    nombre = request.form['txtnombre']
    apellido = request.form['txtapellido']
    cargo = request.form['txtcargo']
    horas = int(request.form['txthoras'])
    bonificacion = float(request.form['txtbonificacion'])

    # salario base
    if cargo.lower() == "gerente":
        salariobase = 5000000
    elif cargo.lower() == "administrador":
        salariobase = 3500000
    elif cargo.lower() == "contador":
        salariobase = 2800000
    else:
        salariobase = 1800000

    # cálculos
    totalExtras = horas * 3000
    salariobruto = salariobase + totalExtras + bonificacion
    salud = salariobruto * 0.04
    pension = salariobruto * 0.04
    salarioneto = salariobruto - salud - pension

    con = conectar()
    cursor = con.cursor()

    cursor.execute("SELECT * FROM empleados WHERE documento=%s", (documento,))
    
    if cursor.fetchone():
        flash("Empleado ya existe", "warning")
    else:
        cursor.execute("""
            INSERT INTO empleados 
            (documento, nombre, apellido, cargo, salariobase, horasextras, bonificacion, salud, pension, salarioneto, id_dep)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (documento, nombre, apellido, cargo, salariobase, horas, bonificacion, int(salud), int(pension), int(salarioneto), 1))

        con.commit()
        flash("Empleado registrado correctamente", "success")

    return redirect(url_for('index'))

# eliminar usuario
@app.route('/eliminar/<int:id>')
def eliminarusu(id):
    if 'usuario' not in session:
        return redirect(url_for('login'))

    con = conectar()
    cursor = con.cursor()

    #buscar el usuario
    sql = "SELECT rol FROM usuarios WHERE id_usu = %s"
    cursor.execute(sql, (id,))
    usuario = cursor.fetchone()

    #validar el rol de usuario
    if usuario:
        rol = usuario[0]
        if rol == 'admin':
            flash("No se puede eliminar el administrador", "danger")
        else:
            cursor.execute("DELETE FROM usuarios WHERE id_usu = %s", (id,))
            con.commit()
            flash("Usuario eliminado correctamente", "success")

    cursor.close()
    con.close()
    return redirect(url_for('index'))
if __name__ == '__main__':
    app.run(debug=True)