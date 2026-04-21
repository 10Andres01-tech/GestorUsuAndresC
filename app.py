from flask import Flask, render_template, request, redirect, flash, session, url_for
from database import conectar

app = Flask(__name__)
app.secret_key = "clave_super_segura"

# login

@app.route('/')
def login():
    return render_template("login.html")


@app.route('/login', methods=['POST'])
def login_form():
    user = request.form['txtusuario']
    password = request.form['txtcontrasena']

    con = conectar()
    cursor = con.cursor()

    cursor.execute("SELECT * FROM usuarios WHERE usuario = %s AND password = %s", (user, password))
    resultado = cursor.fetchone()

    if resultado:
        rol = resultado[3]

        
        session['usuario'] = user
        session['rol'] = rol

        
        if rol == "admin":
            return redirect(url_for('index'))
        else:
            return "Bienvenido empleado"
    else:
        flash("Usuario o contraseña incorrecta", "danger")
        return redirect(url_for('login'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# indexx
@app.route('/index')
def index():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    con = conectar()
    cursor = con.cursor()

    cursor.execute("SELECT * FROM usuarios")
    lista = cursor.fetchall()

    cursor.execute("SELECT * FROM empleados")
    empleados = cursor.fetchall()

    empleados_calculados = []

    for e in empleados:
        empleados_calculados.append({
            "id": e[0],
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
   
    return render_template("index.html", lista=lista, empleados=empleados_calculados)

# usuarios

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


@app.route('/eliminar/<int:id>')
def eliminarusu(id):
    if 'usuario' not in session:
        return redirect(url_for('login'))

    con = conectar()
    cursor = con.cursor()

    cursor.execute("SELECT rol FROM usuarios WHERE id_usu = %s", (id,))
    usuario = cursor.fetchone()

    if usuario:
        if usuario[0] == 'admin':
            flash("No se puede eliminar el administrador", "danger")
        else:
            cursor.execute("DELETE FROM usuarios WHERE id_usu = %s", (id,))
            con.commit()
            flash("Usuario eliminado correctamente", "success")

    return redirect(url_for('index'))

#editar usus

@app.route('/editarusu/<int:id>')
def editarusu(id):
    con = conectar()
    cursor = con.cursor()

    cursor.execute("SELECT * FROM usuarios WHERE id_usu = %s", (id,))
    usuario = cursor.fetchone()

    return render_template("editarusuario.html", usu=usuario)


@app.route('/actualizar_usuario', methods=['POST'])
def actualizar_usuario():
    id = request.form['id']
    usuario = request.form['txtusuario']
    password = request.form['txtpassword']

    con = conectar()
    cursor = con.cursor()

    cursor.execute(
        "UPDATE usuarios SET usuario=%s, password=%s WHERE id_usu=%s",
        (usuario, password, id)
    )
    con.commit()

    flash("Usuario actualizado correctamente", "success")
    return redirect(url_for('index'))

# empleadOs

@app.route('/guardar_empleado', methods=['POST'])
def guardar_empleado():
    documento = request.form['txtdocumento']
    nombre = request.form['txtnombre']
    apellido = request.form['txtapellido']
    cargo = request.form['txtcargo']
    horas = int(request.form['txthorasextras'])
    bonificacion = float(request.form['txtbonificacion'])
    area = request.form['txtarea'] 

    if cargo.lower() == "gerente":
        salariobase = 5000000
    elif cargo.lower() == "administrador":
        salariobase = 3500000
    elif cargo.lower() == "contador":
        salariobase = 2800000
    else:
        salariobase = 1800000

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
        """, (documento, nombre, apellido, cargo, salariobase, horas, bonificacion, int(salud), int(pension), int(salarioneto), area))  # 👈 AQUÍ CAMBIA

        con.commit()
        flash("Empleado registrado correctamente", "success")

    return redirect(url_for('index'))

# elmimanr empleados mas usarios

@app.route('/eliminaremple/<int:id>')
def eliminaremple(id):
    con = conectar()
    cursor = con.cursor()

    cursor.execute("SELECT documento FROM empleados WHERE id = %s", (id,))
    empleado = cursor.fetchone()

    if empleado:
        documento = empleado[0]

        cursor.execute("DELETE FROM empleados WHERE id = %s", (id,))
        cursor.execute("DELETE FROM usuarios WHERE documento = %s", (documento,))
        con.commit()

        flash("Empleado y usuario eliminados correctamente", "success")

    return redirect(url_for('index'))

# editar empleados

@app.route('/editaremple/<int:id>')
def editaremple(id):
    con = conectar()
    cursor = con.cursor()

    cursor.execute("SELECT * FROM empleados WHERE id = %s", (id,))
    empleado = cursor.fetchone()

    return render_template("editarempleado.html", emp=empleado)


@app.route('/actualizar_empleado', methods=['POST'])
def actualizar_empleado():
    id = request.form['id']
    nombre = request.form['txtnombre']
    apellido = request.form['txtapellido']
    cargo = request.form['txtcargo']
    horas = int(request.form['txthorasextras'])
    bonificacion = float(request.form['txtbonificacion'])

    if cargo.lower() == "gerente":
        salariobase = 5000000
    elif cargo.lower() == "administrador":
        salariobase = 3500000
    elif cargo.lower() == "contador":
        salariobase = 2800000
    else:
        salariobase = 1800000

    totalExtras = horas * 3000
    salariobruto = salariobase + totalExtras + bonificacion
    salud = salariobruto * 0.04
    pension = salariobruto * 0.04
    salarioneto = salariobruto - salud - pension

    con = conectar()
    cursor = con.cursor()

    cursor.execute("""
    UPDATE empleados 
    SET nombre=%s, apellido=%s, cargo=%s, horasextras=%s, bonificacion=%s, salud=%s, pension=%s, salarioneto=%s
    WHERE id=%s""", (nombre, apellido, cargo, horas, bonificacion, int(salud), int(pension), int(salarioneto), id))
    con.commit()

    flash("Empleado actualizado correctamente", "success")
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)