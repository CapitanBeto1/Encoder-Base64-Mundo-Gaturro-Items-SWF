"""Scripts NPC y Encodes.

Un Script es el programa en el lenguaje de los NPC del juego; un Encode es ese
Script en Base64, listo para que el juego lo cargue en lugar de `lola.npc`.
"""

import base64
import binascii
import json
import re

INDENTACION = "    "

# Líneas que forman parte de un Script que solo agrega Items.
_LINEA_INVENTORY_ADD = re.compile(r"^inventory\.add\s+(\d+)\s+(\S+)$")
_LINEA_INVENTORY_ADD_OPTIONS = re.compile(r"^inventory\.addOptions\s+(\S+)\s+(\d+)\s+\S+.*$")
_LINEAS_DE_AGREGAR_ITEMS = (
    re.compile(r"^\S+: DO$"),
    re.compile(r"^on activate \S+$"),
    re.compile(r"^user\.state get$"),
    re.compile(r"^after \d+ \S+$"),
    re.compile(r"^user\.attr \S+ \S+$"),
    _LINEA_INVENTORY_ADD,
    _LINEA_INVENTORY_ADD_OPTIONS,
)


class EncodeInvalido(Exception):
    """El texto no es un Encode."""


def _lineas_del_gaturro(colores: dict | None, emote: str | None) -> list[str]:
    """Los colores y la emoción que el Encode le pone al Gaturro (`user.attr`)."""
    return _lineas_colores(colores or {}) + ([f"{INDENTACION}user.attr emote {emote}"] if emote else [])


def _lineas_colores(colores: dict) -> list[str]:
    """Líneas `user.attr colorN <entero>` para aplicar colores al avatar.

    Convierte el color de hex (#RRGGBB) a entero porque el juego lo espera así
    (el mismo formato que usa `adds.color1` en los AS3 de los items).
    """
    return [f"{INDENTACION}user.attr {c} {int(v.lstrip('#'), 16)}" for c, v in colores.items()]


def generar_script(pedidos: list[tuple[str, int]], colores: dict | None = None, emote: str | None = None) -> str:
    """Script que agrega cada Item en su cantidad, encadenando un bloque `A<n>` por Item.

    El formato (incluida la línea de 4 espacios tras `on activate` y los dos saltos
    finales) reproduce el de los Encodes que ya se sabe que funcionan en el juego.
    Con `colores` ({"color1": "#RRGGBB", …}) o `emote` ("smile"…), el primer bloque además se los pone al Gaturro
    (`user.attr`): llegan junto con el Look, la Prenda trucada o la acción.
    """
    lineas = ["INICIO: DO", f"{INDENTACION}on activate A1", INDENTACION]
    for n, (ruta, cantidad) in enumerate(pedidos, start=1):
        siguiente = f"A{n + 1}" if n < len(pedidos) else "INICIO"
        lineas += [
            f"A{n}: DO",
            f"{INDENTACION}user.state get",
            f"{INDENTACION}inventory.add {cantidad} {ruta}",
            *(_lineas_del_gaturro(colores, emote) if n == 1 else []),
            f"{INDENTACION}after 1 {siguiente}",
        ]
        if n < len(pedidos):
            lineas.append("")
    return "\n".join(lineas) + "\n\n"


def generar_script_con_atributos(pedidos: list[tuple[str, int, dict]], colores: dict | None = None,
                                 emote: str | None = None) -> str:
    """Como `generar_script`, pero cada Item llega con atributos propios (`inventory.addOptions`).

    `inventory.addOptions <Item> <cantidad> <catálogo> <atributos>` del juego (`NpcActionRunner.addItemWithOptions`)
    los suma a los del Item al recibirlo (`mergeAttrs` en `InventoryUtil.doAcquireObject`), y el servidor los guarda
    en ese objeto: el mismo Item puede llegar varias veces, cada una con otros atributos, sin trucar su SWF. Los
    atributos van como JSON sin espacios, porque el guion separa los argumentos por espacios (y no deja comillas
    dentro de un argumento entre comillas). Sin catálogo: `null`. `colores` y `emote`: como en `generar_script`."""
    lineas = ["INICIO: DO", f"{INDENTACION}on activate A1", INDENTACION]
    for n, (ruta, cantidad, atributos) in enumerate(pedidos, start=1):
        texto = json.dumps(atributos, separators=(",", ":"), ensure_ascii=True)
        if any(c.isspace() for c in texto):
            raise ValueError(f"los atributos de {ruta} no pueden tener espacios")
        siguiente = f"A{n + 1}" if n < len(pedidos) else "INICIO"
        lineas += [
            f"A{n}: DO",
            f"{INDENTACION}user.state get",
            f"{INDENTACION}inventory.addOptions {ruta} {cantidad} null {texto}",
            *(_lineas_del_gaturro(colores, emote) if n == 1 else []),
            f"{INDENTACION}after 1 {siguiente}",
        ]
        if n < len(pedidos):
            lineas.append("")
    return "\n".join(lineas) + "\n\n"


def leer_script(script: str) -> tuple[list[tuple[str, int]], bool]:
    """(Items y cantidades que agrega el Script, si además hace otras cosas).

    Un Item que aparece varias veces suma sus cantidades.
    """
    pedidos: dict[str, int] = {}
    otros_comandos = False
    for linea in script.splitlines():
        linea = linea.strip()
        if not linea:
            continue
        if agregado := _LINEA_INVENTORY_ADD.match(linea):
            ruta = agregado.group(2)
            pedidos[ruta] = pedidos.get(ruta, 0) + int(agregado.group(1))
        elif con_attrs := _LINEA_INVENTORY_ADD_OPTIONS.match(linea):
            ruta = con_attrs.group(1)
            pedidos[ruta] = pedidos.get(ruta, 0) + int(con_attrs.group(2))
        elif not any(p.match(linea) for p in _LINEAS_DE_AGREGAR_ITEMS):
            otros_comandos = True
    return list(pedidos.items()), otros_comandos


def generar_script_monedas(cantidad: int) -> str:
    """Script que da `cantidad` monedas al jugador via `reward.coin`."""
    cant = str(cantidad)
    return (
        f"initial: DO\n"
        f"{INDENTACION}on activate Ghoster\n"
        f"\n"
        f"Ghoster: DO\n"
        f"{INDENTACION}user.state get\n"
        f'{INDENTACION}modal.show "{cant}" "dailyBonus/props.moneda"\n'
        f"{INDENTACION}    inventory.add 1 monedas.sss\n"
        f"{INDENTACION}reward.coin {cant}\n"
        f"{INDENTACION}    goto initial\n"
    )


# La experiencia que pide cada nivel, del 1 al 99 (`ProfileStats.data.levels` del cliente).
EXPERIENCIA_POR_NIVEL = (
    0, 300, 500, 700, 900, 1100, 1300, 1500, 1700, 1900, 2100, 2300, 2500, 2700, 2900, 3100, 3300, 3600, 3900,
    4200, 4500, 4800, 5100, 5400, 5700, 6000, 6400, 6800, 7200, 7600, 8000, 8400, 8800, 9200, 9600, 10000, 10500,
    11000, 11500, 12000, 12500, 13000, 13500, 14000, 14500, 15000, 15750, 16500, 17250, 18000, 18750, 19500, 20250,
    21000, 21750, 22500, 23250, 24000, 25000, 26000, 27000, 28000, 29000, 30000, 31000, 32000, 33000, 34000, 35000,
    36000, 38000, 40000, 42000, 44000, 46000, 48000, 50000, 53000, 56000, 59000, 62000, 65000, 68000, 71000, 74000,
    77000, 80000, 84000, 88000, 92000, 96000, 100000, 104000, 108000, 112000, 116000, 120000, 125000, 130000,
)
NIVEL_MAXIMO = len(EXPERIENCIA_POR_NIVEL)
# Lo último lo suma `levelup.explorer` (da de 10 a 100): así el juego recalcula el nivel en el momento y, si sube,
# muestra su cartel de «subiste de nivel» con el premio de ese nivel.
_EXPERIENCIA_DEL_LEVELUP = 10
# El Item que llega a la mochila para subir de nivel: un objeto de la casa, sin ropa ni comportamiento propio.
OBJETO_DE_NIVEL = "virtualGoods.tostadora"


def _experiencia_repartida(experiencia: int) -> dict[str, int]:
    """`experiencia` repartida en partes iguales entre las tres habilidades, cuya suma es el nivel."""
    tercio = experiencia // 3
    return {"social": tercio, "competitive": tercio, "explorer": experiencia - 2 * tercio}


def generar_script_nivel(nivel: int) -> str:
    """Script que deja al jugador en `nivel`.

    El nivel es la suma de la experiencia de las tres habilidades (`level/social`, `level/competitive`,
    `level/explorer`); el Script las reemplaza repartiendo la experiencia de ese nivel en partes iguales.
    """
    habilidades = _experiencia_repartida(max(EXPERIENCIA_POR_NIVEL[nivel - 1] - _EXPERIENCIA_DEL_LEVELUP, 0))
    return (
        f"initial: DO\n"
        f"{INDENTACION}on activate Ghoster\n"
        f"\n"
        f"Ghoster: DO\n"
        + "".join(f"{INDENTACION}user.attr level/{nombre} {valor}\n" for nombre, valor in habilidades.items())
        + f"{INDENTACION}levelup.explorer {_EXPERIENCIA_DEL_LEVELUP}\n"
        f"{INDENTACION}    goto initial\n"
    )


def atributos_objeto_de_nivel(nivel: int) -> dict:
    """Atributos de un Item de mochila que, cada vez que se usa, deja al jugador en `nivel`.

    Al usar un Item de mochila, el juego le pone al Gaturro sus atributos `attr_*` (`BagGuiModal`). Las tres
    habilidades se guardan juntas en el atributo `level` del Gaturro, como texto JSON: `attr_level` lo reemplaza.
    Sin `uses`, se puede usar sin límite. El juego recalcula el nivel al cambiar de sala.
    """
    experiencia = json.dumps(_experiencia_repartida(EXPERIENCIA_POR_NIVEL[nivel - 1]), separators=(",", ":"))
    return {"grabbable": True, "session": False, "attr_level": experiencia}


def codificar(script: str) -> str:
    return base64.b64encode(script.encode("utf-8")).decode("ascii")


def decodificar(encode: str) -> str:
    """Script de un Encode. Se ignoran espacios y saltos de línea dentro del Encode."""
    compacto = "".join(encode.split())
    if not compacto:
        raise EncodeInvalido("El Encode está vacío")
    try:
        datos = base64.b64decode(compacto, validate=True)
    except (binascii.Error, ValueError) as e:
        raise EncodeInvalido("El texto no es un Encode (Base64 inválido)") from e
    try:
        script = datos.decode("utf-8")
    except UnicodeDecodeError:
        script = datos.decode("latin-1")
    # Un texto cualquiera puede ser Base64 válido por casualidad, pero decodifica a bytes sin sentido.
    if any(not c.isprintable() and c not in "\t\r\n" for c in script):
        raise EncodeInvalido("El texto no es un Encode")
    return script
