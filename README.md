# Sistema Distribuido con Frontend, Backend y Redis

## Descripción general

Este proyecto consiste en la implementación de un sistema distribuido utilizando tres máquinas virtuales Linux. Cada máquina virtual cumple una responsabilidad específica dentro del sistema: una se encarga del frontend, otra del backend y la tercera funciona como caché utilizando Redis.

El sistema permite que un usuario ingrese un valor de `x` desde una página web. Luego, ese valor es enviado al backend, donde se resuelve la ecuación:

y = 2x² + 5x + 3

Antes de calcular el resultado, el backend consulta si ese valor ya fue calculado anteriormente y si se encuentra guardado en Redis. Si el resultado está en caché, se devuelve directamente desde Redis. Si no está guardado, el backend realiza el cálculo, guarda el resultado en Redis y luego responde al frontend.

De esta forma, el sistema demuestra el funcionamiento de una arquitectura distribuida con separación de responsabilidades y uso de memoria caché.

## Objetivo del proyecto

El objetivo principal del proyecto es construir un sistema distribuido básico compuesto por tres servidores independientes, donde cada uno cumpla una función determinada.

La primera máquina virtual corresponde al frontend, que permite la interacción con el usuario mediante una página web.

La segunda máquina virtual corresponde al backend, que recibe las solicitudes del frontend, procesa los datos y resuelve la ecuación solicitada.

La tercera máquina virtual corresponde a Redis, que funciona como caché para guardar temporalmente los resultados de consultas anteriores.

Este diseño permite comprender cómo distintos servicios pueden comunicarse entre sí dentro de una red, separando la interfaz de usuario, la lógica de negocio y el almacenamiento temporal.

## Arquitectura del sistema

La arquitectura del sistema está compuesta por tres máquinas virtuales:

VM1: Frontend
VM2: Backend
VM3: Caché Redis

El flujo de una consulta es el siguiente:

Cliente → Frontend → Backend → Redis

El flujo de respuesta es:

Redis o Backend → Backend → Frontend → Cliente

Cuando el cliente ingresa un valor de `x`, el frontend envía la consulta al backend. El backend primero consulta en Redis si ya existe un resultado para ese valor. Si Redis tiene el dato guardado, el backend lo recupera y lo devuelve al frontend. Si Redis no tiene el dato, el backend calcula el resultado de la ecuación, lo guarda en Redis y luego responde.

## Funcionamiento del frontend

El frontend está compuesto por un archivo `index.html`. Su función principal es mostrar una página web sencilla donde el usuario puede ingresar un valor numérico para `x`.

La página contiene un campo de entrada, un botón para realizar la consulta y una sección donde se muestra el resultado recibido desde el backend.

Cuando el usuario presiona el botón “Calcular”, se ejecuta una función en JavaScript. Esta función toma el valor ingresado por el usuario y realiza una petición HTTP al backend.

Por ejemplo, si el usuario ingresa el valor `4`, el frontend envía una consulta al backend con la siguiente forma:

http://10.0.2.16:5000/calcular?x=4

La IP `10.0.2.16` corresponde a la máquina virtual donde se ejecuta el backend. Esta dirección puede variar según la configuración de red utilizada en VirtualBox.

## Funcionamiento del backend

El backend está desarrollado en Python utilizando el framework Flask.

Su función es recibir el valor de `x` enviado desde el frontend, verificar si el resultado ya se encuentra guardado en Redis y devolver una respuesta.

El backend tiene una ruta principal que permite comprobar si el servidor está funcionando correctamente. También tiene una ruta llamada `/calcular`, que recibe el valor de `x` y realiza el proceso de consulta o cálculo.

Cuando el backend recibe una solicitud, primero valida que el valor ingresado sea numérico. Luego genera una clave para buscar en Redis. Por ejemplo, si el valor ingresado es `4`, la clave puede ser:

resultado:x:4.0

Después de generar la clave, el backend consulta Redis. Si la clave existe, significa que ese valor ya fue consultado anteriormente. En ese caso, el backend devuelve el resultado guardado e indica que el origen de la respuesta fue la caché Redis.

Si la clave no existe en Redis, el backend calcula la ecuación:

y = 2x² + 5x + 3

Luego guarda el resultado en Redis durante un tiempo determinado y responde al frontend indicando que el origen fue el backend calculado.

## Funcionamiento de Redis como caché

Redis es una herramienta de almacenamiento en memoria. En este proyecto se utiliza como memoria caché.

Una caché sirve para guardar temporalmente información que ya fue consultada o calculada anteriormente. Esto permite evitar repetir operaciones innecesarias.

En este sistema, Redis guarda los resultados de las consultas realizadas al backend.

Por ejemplo, si el usuario consulta:

x = 4

El backend calcula:

y = 2(4²) + 5(4) + 3
y = 2(16) + 20 + 3
y = 32 + 20 + 3
y = 55

Luego guarda en Redis un dato similar a este:

resultado:x:4.0 → 55

Si más adelante el usuario vuelve a consultar `x = 4`, el backend ya no necesita calcular nuevamente la ecuación. Primero busca en Redis, encuentra el resultado guardado y lo devuelve directamente.

Esto demuestra el uso de caché dentro de un sistema distribuido.

## Tecnologías utilizadas

Para el desarrollo del sistema se utilizaron las siguientes tecnologías:

HTML para construir la página del frontend.

JavaScript para enviar solicitudes desde el frontend hacia el backend.

Python como lenguaje de programación del backend.

Flask como framework para crear el servidor backend.

Redis como sistema de caché.

Ubuntu Server como sistema operativo de las máquinas virtuales.

VirtualBox para crear y administrar las máquinas virtuales.

GitHub para subir y documentar el proyecto.

## Estructura del proyecto

La estructura del proyecto es la siguiente:

sistema-distribuido-redis/
backend/
app.py
requirements.txt
frontend/
index.html
README.md

La carpeta `backend` contiene el código del servidor desarrollado en Python.

La carpeta `frontend` contiene el archivo HTML que permite al usuario interactuar con el sistema.

El archivo `README.md` contiene la documentación del proyecto.

## Código del backend

El archivo `app.py` contiene el servidor backend. Este servidor recibe las consultas, se conecta con Redis y calcula la ecuación cuando es necesario.

Código utilizado:

from flask import Flask, request, jsonify
from flask_cors import CORS
import redis
import os

app = Flask(**name**)
CORS(app)

REDIS_HOST = os.getenv("REDIS_HOST", "10.0.2.17")
REDIS_PORT = 6379

cache = redis.Redis(
host=REDIS_HOST,
port=REDIS_PORT,
decode_responses=True
)

def calcular_y(x):
return 2 * (x ** 2) + 5 * x + 3

@app.route("/", methods=["GET"])
def home():
return jsonify({
"mensaje": "Backend funcionando correctamente",
"formula": "y = 2x^2 + 5x + 3"
})

@app.route("/calcular", methods=["GET"])
def calcular():
x_param = request.args.get("x")

```
if x_param is None:
    return jsonify({
        "error": "Debe enviar un valor para x"
    }), 400

try:
    x = float(x_param)
except ValueError:
    return jsonify({
        "error": "El valor de x debe ser numerico"
    }), 400

clave_cache = f"resultado:x:{x}"

resultado_cache = cache.get(clave_cache)

if resultado_cache is not None:
    return jsonify({
        "x": x,
        "y": float(resultado_cache),
        "origen": "cache Redis"
    })

y = calcular_y(x)

cache.setex(clave_cache, 600, y)

return jsonify({
    "x": x,
    "y": y,
    "origen": "backend calculado"
})
```

if **name** == "**main**":
app.run(host="0.0.0.0", port=5000)

## Explicación del código del backend

Primero se importan las librerías necesarias. Flask permite crear el servidor backend. CORS permite que el frontend pueda comunicarse con el backend aunque estén en distintas máquinas o puertos. La librería Redis permite conectar Python con el servidor Redis. La librería `os` se utiliza para leer variables de entorno, como la IP de Redis.

Luego se crea la aplicación Flask y se habilita CORS.

Después se define la IP donde está Redis. En este caso se usa como valor por defecto la IP `10.0.2.17`, que representa la máquina virtual de caché.

La función `calcular_y(x)` representa el modelo que resuelve la ecuación:

y = 2x² + 5x + 3

La ruta `/` sirve para verificar que el backend esté funcionando.

La ruta `/calcular` recibe el valor de `x` desde la URL. Primero valida que el valor exista y que sea numérico. Luego crea una clave para buscar en Redis.

Si Redis tiene el resultado guardado, el backend devuelve ese valor indicando que el origen fue “cache Redis”.

Si Redis no tiene el resultado guardado, el backend calcula la ecuación, guarda el resultado durante 600 segundos y devuelve la respuesta indicando que el origen fue “backend calculado”.

## Dependencias del backend

El archivo `requirements.txt` contiene las librerías necesarias para ejecutar el backend:

flask
flask-cors
redis

Flask se utiliza para crear el servidor web.

Flask-CORS permite la comunicación entre frontend y backend.

Redis permite que Python pueda conectarse al servidor Redis.

## Código del frontend

El archivo `index.html` contiene la página web del sistema.

Código utilizado:

<!DOCTYPE html>

<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Sistema Distribuido con Redis</title>
</head>
<body>
    <h1>Sistema distribuido con Backend y Redis</h1>

```
<p>Ingrese un valor para x:</p>

<input type="number" id="valorX" placeholder="Ejemplo: 4">
<button onclick="consultar()">Calcular</button>

<h2>Resultado</h2>
<pre id="resultado"></pre>

<script>
    async function consultar() {
        const x = document.getElementById("valorX").value;

        if (x === "") {
            alert("Ingrese un valor para x");
            return;
        }

        const BACKEND_URL = "http://10.0.2.16:5000";
        const url = `${BACKEND_URL}/calcular?x=${x}`;

        try {
            const respuesta = await fetch(url);
            const datos = await respuesta.json();

            document.getElementById("resultado").textContent =
                JSON.stringify(datos, null, 2);
        } catch (error) {
            document.getElementById("resultado").textContent =
                "Error al consultar el backend";
        }
    }
</script>
```

</body>
</html>

## Explicación del código del frontend

El frontend muestra una página web simple con un título, un campo para ingresar el valor de `x`, un botón para calcular y una sección para mostrar el resultado.

Cuando el usuario hace clic en el botón “Calcular”, se ejecuta la función `consultar()`.

Esta función obtiene el valor ingresado, verifica que no esté vacío y arma la URL para consultar al backend.

Luego utiliza `fetch` para enviar la consulta al backend. Cuando recibe la respuesta, la transforma a formato JSON y la muestra en pantalla.

Si ocurre un error, por ejemplo si el backend no está ejecutándose, se muestra el mensaje “Error al consultar el backend”.

## Instalación de Redis en la VM3

En la máquina virtual destinada a caché se debe instalar Redis con los siguientes comandos:

sudo apt update

sudo apt install redis-server -y

Luego se verifica que Redis esté funcionando con el comando:

redis-cli ping

Si Redis está funcionando correctamente, debe responder:

PONG

Para permitir que el backend pueda conectarse a Redis desde otra máquina virtual, se debe editar el archivo de configuración:

sudo nano /etc/redis/redis.conf

Dentro del archivo se busca la línea:

bind 127.0.0.1 -::1

Y se cambia por:

bind 0.0.0.0

También se busca la línea:

protected-mode yes

Y se cambia por:

protected-mode no

Después se reinicia Redis:

sudo systemctl restart redis-server

También se puede habilitar Redis para que inicie automáticamente:

sudo systemctl enable redis-server

## Ejecución del backend en la VM2

En la máquina virtual del backend se debe ingresar a la carpeta del proyecto y luego a la carpeta `backend`.

Los comandos son:

cd backend

python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt

export REDIS_HOST=10.0.2.17

python app.py

El comando `python3 -m venv venv` crea un entorno virtual para instalar las dependencias del proyecto.

El comando `source venv/bin/activate` activa ese entorno virtual.

El comando `pip install -r requirements.txt` instala las librerías necesarias.

El comando `export REDIS_HOST=10.0.2.17` indica la IP de la máquina virtual donde está Redis.

Finalmente, `python app.py` inicia el backend en el puerto 5000.

## Ejecución del frontend en la VM1

En la máquina virtual del frontend se debe ingresar a la carpeta `frontend` y ejecutar un servidor web simple con Python.

Los comandos son:

cd frontend

python3 -m http.server 8080

Luego se puede acceder desde el navegador a la dirección:

http://10.0.2.15:8080

Desde esa página se ingresa un valor para `x` y se consulta el resultado.

## Prueba del sistema

Para comprobar que el sistema funciona correctamente, se debe consultar dos veces el mismo valor de `x`.

Por ejemplo:

x = 4

En la primera consulta, Redis todavía no tiene guardado el resultado. Por eso, el backend calcula la ecuación y responde:

{
"x": 4,
"y": 55,
"origen": "backend calculado"
}

Esto significa que el resultado fue calculado por el backend.

Luego se vuelve a consultar el mismo valor:

x = 4

En la segunda consulta, Redis ya tiene guardado el resultado. Por eso, el backend responde:

{
"x": 4,
"y": 55,
"origen": "cache Redis"
}

Esto significa que el resultado fue recuperado desde Redis y no fue necesario calcularlo nuevamente.

## Comandos para crear la estructura del proyecto en Windows

Como el proyecto fue armado desde Visual Studio Code en Windows, se pueden utilizar los siguientes comandos desde la terminal:

mkdir sistema-distribuido-redis

cd sistema-distribuido-redis

mkdir backend

mkdir frontend

type nul > backend\app.py

type nul > backend\requirements.txt

type nul > frontend\index.html

type nul > README.md

Luego se puede abrir la carpeta en Visual Studio Code con:

code .

## Comandos para subir el proyecto a GitHub

Una vez terminado el proyecto, se puede subir a GitHub con los siguientes comandos:

git init

git add .

git commit -m "Proyecto sistema distribuido con frontend backend y Redis"

git branch -M main

git remote add origin https://github.com/tu-usuario/sistema-distribuido-redis.git

git push -u origin main

En el comando del repositorio remoto, se debe reemplazar `tu-usuario` por el nombre real de usuario de GitHub.

## Conclusión

Este proyecto demuestra el funcionamiento básico de un sistema distribuido separado en tres componentes principales: frontend, backend y caché.

El frontend se encarga de la interacción con el usuario.

El backend procesa las solicitudes, valida los datos, consulta Redis y calcula la ecuación cuando es necesario.

Redis funciona como caché, almacenando temporalmente los resultados ya consultados.

Gracias a esta arquitectura, cada máquina virtual cumple una responsabilidad específica. Además, el uso de Redis permite evitar cálculos repetidos y mejorar la eficiencia del sistema cuando se realizan consultas iguales.
