# Importamos Flask para crear el servidor backend
from flask import Flask, request, jsonify

# Importamos CORS para permitir que el frontend pueda consultar al backend
from flask_cors import CORS

# Importamos redis para conectarnos con la VM donde está Redis
import redis

# Importamos os para poder leer variables de entorno, como la IP de Redis
import os


# Creamos la aplicación Flask
app = Flask(__name__)

# Habilitamos CORS.
# Esto permite que el frontend, que corre en otra VM o puerto,
# pueda hacer peticiones al backend sin ser bloqueado por el navegador.
CORS(app)


# Dirección IP de la máquina virtual donde está Redis.
# Si existe una variable de entorno llamada REDIS_HOST, usa esa.
# Si no existe, usa por defecto la IP 10.0.2.17.
REDIS_HOST = os.getenv("REDIS_HOST", "10.0.2.17")

# Puerto por defecto de Redis
REDIS_PORT = 6379


# Creamos la conexión con Redis.
# decode_responses=True hace que Redis devuelva texto normal
# en vez de bytes.
cache = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    decode_responses=True
)


# Esta función representa el "modelo" que resuelve la ecuación.
# Recibe un valor de x y devuelve el resultado de:
# y = 2x^2 + 5x + 3
def calcular_y(x):
    return 2 * (x ** 2) + 5 * x + 3


# Ruta principal del backend.
# Sirve para comprobar que el backend está funcionando.
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "mensaje": "Backend funcionando correctamente",
        "formula": "y = 2x^2 + 5x + 3"
    })


# Ruta que recibe el valor de x desde el frontend.
# Ejemplo de uso:
# http://10.0.2.16:5000/calcular?x=4
@app.route("/calcular", methods=["GET"])
def calcular():

    # Obtenemos el valor de x que viene en la URL.
    # Por ejemplo, si la URL es /calcular?x=4,
    # entonces x_param va a valer "4".
    x_param = request.args.get("x")

    # Si no se envió ningún valor para x, devolvemos un error.
    if x_param is None:
        return jsonify({
            "error": "Debe enviar un valor para x"
        }), 400

    # Intentamos convertir x a número decimal.
    # Esto permite usar valores como 4, 2.5, 10, etc.
    try:
        x = float(x_param)
    except ValueError:
        return jsonify({
            "error": "El valor de x debe ser numerico"
        }), 400


    # Creamos una clave para buscar en Redis.
    # Por ejemplo, si x = 4, la clave será:
    # resultado:x:4.0
    clave_cache = f"resultado:x:{x}"


    # Primero consultamos en Redis si ya existe un resultado
    # guardado para esa x.
    resultado_cache = cache.get(clave_cache)


    # Si Redis devuelve algo, significa que esa consulta ya se hizo antes.
    # Entonces no calculamos de nuevo, simplemente devolvemos el resultado.
    if resultado_cache is not None:
        return jsonify({
            "x": x,
            "y": float(resultado_cache),
            "origen": "cache Redis"
        })


    # Si el resultado no estaba en Redis, el backend calcula la ecuación.
    y = calcular_y(x)


    # Guardamos el resultado en Redis durante 600 segundos.
    # 600 segundos equivalen a 10 minutos.
    # Esto significa que, durante ese tiempo, si se vuelve a consultar
    # la misma x, el resultado saldrá desde la caché.
    cache.setex(clave_cache, 600, y)


    # Devolvemos el resultado calculado por el backend.
    return jsonify({
        "x": x,
        "y": y,
        "origen": "backend calculado"
    })


# Esta parte permite ejecutar el servidor directamente con:
# python app.py
if __name__ == "__main__":

    # host="0.0.0.0" permite que el backend sea accesible
    # desde otras máquinas virtuales, no solo desde la misma máquina.
    # port=5000 indica que el backend escucha en el puerto 5000.
    app.run(host="0.0.0.0", port=5000)