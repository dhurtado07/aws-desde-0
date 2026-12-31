"""Repite en segundos los pasos que ya hiciste a mano en las clases anteriores.

python3 montar.py 6   deja la nube como quedó al terminar la clase 6
python3 montar.py 7   deja la nube como quedó al terminar la clase 7
python3 montar.py 9   deja la nube como quedó al terminar la clase 9
"""

import io
import json
import runpy
import sys
import zipfile
from pathlib import Path

import boto3

hasta = int(sys.argv[1])
CUENTA = "000000000000"


def tabla():
    """Clase 4: la tabla de pedidos."""
    pedidos = boto3.resource("dynamodb").create_table(**json.loads(Path("tabla.json").read_text()))
    pedidos.wait_until_exists()
    print("Tabla: pedidos")


def rol():
    """Clase 6: la identidad que usa la función."""
    boto3.client("iam").create_role(
        RoleName="tienda", AssumeRolePolicyDocument=Path("confianza.json").read_text()
    )
    print("Rol: tienda")


def funcion_y_api():
    """Clase 7: permiso para la tabla, función y puerta de entrada."""
    boto3.client("iam").put_role_policy(
        RoleName="tienda",
        PolicyName="usar-la-tabla",
        PolicyDocument=Path("permiso-tabla.json").read_text(),
    )
    paquete = io.BytesIO()
    with zipfile.ZipFile(paquete, "w") as z:
        z.write("tienda.py")
    funciones = boto3.client("lambda")
    funciones.create_function(
        FunctionName="tienda",
        Runtime="python3.13",
        Handler="tienda.handler",
        Role=f"arn:aws:iam::{CUENTA}:role/tienda",
        Code={"ZipFile": paquete.getvalue()},
    )
    funciones.get_waiter("function_active_v2").wait(FunctionName="tienda")
    api = boto3.client("apigatewayv2").create_api(
        Name="tienda",
        ProtocolType="HTTP",
        Target=f"arn:aws:lambda:us-east-1:{CUENTA}:function:tienda",
    )
    funciones.add_permission(
        FunctionName="tienda",
        StatementId="api",
        Action="lambda:InvokeFunction",
        Principal="apigateway.amazonaws.com",
    )
    Path("api.txt").write_text(api["ApiEndpoint"] + "\n")
    print("Función: tienda")
    print("API: la dirección está en api.txt")


def avisos():
    """Clase 9: el tema, las filas de la cocina y la caja, y el permiso para avisar."""
    boto3.client("sns").create_topic(Name="pedido-nuevo")
    runpy.run_path("colas.py")
    boto3.client("iam").put_role_policy(
        RoleName="tienda",
        PolicyName="avisar",
        PolicyDocument=Path("permiso-avisar.json").read_text(),
    )
    print("Avisos: pedido-nuevo")


tabla()
rol()
if hasta >= 7:
    funcion_y_api()
if hasta >= 9:
    avisos()
