## 02 Config

### Descripción
La clase `Config` almacena los valores de configuración del juego Pac-Man.
Se utiliza el decorador @dataclass para evitar tener que escribir manualmente el método __init__. Se utiliza frozen=True para impedir que los valores de configuración puedan modificarse después de crear el objeto.

| Elemento | Qué es |
|---|---|
| `lives` | Vidas con las que empieza la partida. |
| `points_per_pacgum`, `points_per_super_pacgum`, `points_per_ghost` | Puntos que se consiguen al comer cada elemento. |
| `seed` | Semilla del primer laberinto (el resto son aleatorios). |
| `level_max_time` | Tiempo máximo en segundos por nivel. |
| `levels` | Lista de niveles; cada uno está formado por `(ancho, alto)`. |
| `highscore_filename` | Archivo donde se guardan las mejores puntuaciones. |
| `__init__` (generado) | Constructor que recibe los 8 campos por nombre. |
| `__repr__` y `__eq__` (generados) | Métodos para imprimir el objeto (`print(config)`) y compararlo. |
| `frozen=True` | Impide modificar o reasignar un campo después de crear el objeto. |

### Ejemplo de uso
```py
config = Config(
    lives=3,
    points_per_pacgum=10,
    points_per_super_pacgum=50,
    points_per_ghost=200,
    seed=123,
    level_max_time=60,
    levels=[(10, 5), (15, 8)],
    highscore_filename="highscores.txt"
)
```

## ConfigLoader
Convierte un archivo cualquiera, y puede venir roto, en un `Config` siempre válido, y el resto del juego solo conoce al `Config`.

| Función | Qué hace |
|---|---|
| `_warn(message)` | No está en laa clase, es una función del módulo. Imprime `[Warning] ...`. Todos los avisos pasan por ahí. |
| `load_config(file_path)` | **La única pública que usa el juego.** Llama a `_read_config` dentro de un `try`. Si pasa algo imprevisto, avisa y devuelve el config por defecto. Nunca lanza excepciones. |
| `_read_config(file_path)` | Hace el trabajo real: abre el archivo, comprueba el tamaño, quita comentarios, convierte el JSON y valida cada clave. |
| `remove_comments(content)` | Quita las líneas que empiezan por `#`, porque el JSON estándar no admite comentarios. |
| `_default_config()` | Construye un `Config` entero con los valores por defecto. Se usa cuando el archivo falta o está roto. |
| `_get_int(data, key, default, minimum, maximum)` | Lee un número: si falta, no es entero (ni `true`) o está fuera de rango, avisa y devuelve el valor por defecto. |
| `_get_str(data, key, default)` | Lo mismo para el nombre del archivo de highscore: debe ser texto no vacío, de 255 caracteres como mucho y sin el carácter nulo. |
| `_get_levels(data)` | Lee la lista de niveles: comprueba que es una lista, corta a 100 y salta los inválidos. Si ninguno vale, usa los de por defecto. |
| `_parse_level(level)` | Valida **un** nivel (`[w, h]` o `{"width", "height"}`, de 5 a 50) y lo devuelve como tupla, o `None` si no vale. |


## Pathfinding
| Archivo | Para qué sirve |
|---|---|
| `maze_loader.py` | Traductor. Coge el laberinto del generador externo (números con bits de paredes) y lo convierte en tu Maze, con un conjunto de paredes y otro de pasillos. Si el generador falla, lanza `MazeLoaderError`. |
| `entity.py` | Base común de todo lo que se mueve por el laberinto (Player y Ghost). Guarda posición, dirección y punto de aparición. `move` avanza una casilla solo si es pasillo. `respawn` lo devuelve a su sitio. |
| `player.py` | Pac-Man. Hereda de Entity y añade vidas, puntuación y el control: guarda la dirección que pide el jugador (`handle_input`) y `update` lo mueve según el tiempo transcurrido. `_step` intenta girar hacia lo que pide el jugador y, si hay pared, sigue recto. |
| `pacgum_placer.py` | Repartidor de pacgums. Pone una super en cada esquina y una normal en cada pasillo, menos en el punto de aparición del jugador. |


## Ghost

| Función | Qué hace |
|---|---|
| `__init__()` | Inicializa el fantasma con su posición, dirección, velocidad, estado y temporizadores. |
| `is_edible()` | Comprueba si el fantasma puede ser comido. |
| `become_frightened()` | Cambia el estado a asustado y activa su temporizador. |
| `get_eaten()` | Marca al fantasma como comido si estaba asustado. |
| `change_mode()` | Cambia el estado del fantasma. |
| `update()` | Actualiza los temporizadores y controla el movimiento del fantasma. |
| `_current_speed()` | Calcula la velocidad según el estado del fantasma. |
| `_tick_timers()` | Actualiza los temporizadores y cambia de estado cuando terminan. |
| `get_next_move()` | Decide hacia dónde moverse según el estado del fantasma. |
| `_direction_towards()` | Calcula la dirección hacia el objetivo usando el camino más corto (BFS). |
| `_flee_direction()` | Calcula la dirección para alejarse del jugador. |
| `respawn()` | Reinicia al fantasma en su posición inicial y en estado CHASE. |