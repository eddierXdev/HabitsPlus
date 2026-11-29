# HabitsPlus (LifeOS)

Aplicación de escritorio para seguir hábitos, rutinas, objetivos y estadísticas con un sistema de progresión tipo RPG (XP, niveles y rachas).

> La versión 2 vive en la rama `v2` e incluye una interfaz responsiva rediseñada.

## Descargas

- [HabitsPlus v0.2.0 (Windows x64)](https://github.com/eddierXdev/HabitsPlus/releases/tag/v0.2.0) — interfaz responsiva.
- [HabitsPlus v0.1.0 (Windows x64)](https://github.com/eddierXdev/HabitsPlus/releases/tag/v0.1.0) — primera versión publicada.

## Stack

- Python 3.12+
- Flet (interfaz)
- SQLAlchemy 2 + SQLite
- pytest (pruebas)
- Proveedores de IA intercambiables (implementaciones locales de ejemplo)

Las dependencias opcionales para trabajo futuro (API HTTP, gráficos, migraciones y configuración por `.env`) están declaradas como extras en `pyproject.toml`.

## Estructura

```
app/
  ai/          # Contrato de proveedores de IA y proveedores de ejemplo
  database/    # Motor SQLAlchemy, sesiones e inicialización del esquema
  models/      # Modelos ORM (hábitos, rutinas, objetivos, usuario, estadísticas)
  screens/     # Pantallas Flet (dashboard, hábitos, rutinas, estadísticas, objetivos, perfil)
  services/    # Lógica de dominio y acceso a datos
  utils/       # Utilidades (manejo de errores en handlers)
  widgets/     # Tokens de tema y componentes de layout responsivos
  config.py    # Configuración por variables de entorno
  main.py      # Punto de entrada de la aplicación
main.py        # Alias de compatibilidad
tests/         # Pruebas automatizadas
```

## Interfaz v2

- Todas las pantallas usan un contenedor desplazable: el contenido largo ya no se recorta.
- Métricas y tarjetas se organizan con `ResponsiveRow`, así que se reacomodan al cambiar el ancho de la ventana.
- El panel de navegación se colapsa a iconos en ventanas estrechas (< 1024 px) y muestra etiquetas en ventanas amplias.
- La ventana tiene un tamaño mínimo de 820 × 620 px para evitar layouts rotos.
- Tokens de color, espaciado y tipografía centralizados en `app/widgets/theme.py`.
- Componentes reutilizables (tarjetas de métricas, secciones, estados vacíos, botones y pills) en `app/widgets/layout.py`.
- El gráfico semanal de estadísticas es proporcional al ancho disponible.

## Requisitos funcionales

- Dashboard con nivel, XP, racha, objetivos y progreso.
- Pantallas de rutinas, hábitos, estadísticas, objetivos y perfil.
- Sistema RPG basado en XP por hábito completado.
- IA motivacional con proveedores intercambiables.
- Persistencia local en SQLite.

## Instalación

Solo runtime:

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

Para desarrollo (incluye pytest):

```bash
pip install -r requirements-dev.txt
```

También puedes instalar el proyecto como paquete con extras:

```bash
pip install -e ".[dev]"
# extras disponibles: dev, api, charts, migrations
```

## Ejecución

```bash
python main.py
# o, si instalaste el paquete:
lifeos
```

Por defecto abre la interfaz en el navegador. Para usar la ventana de escritorio:

```bash
set LIFEOS_VIEW=desktop
python main.py
```

Cuando la app está empaquetada (PyInstaller) usa el modo escritorio automáticamente.

## Configuración

Variables de entorno disponibles:

| Variable | Valor por defecto | Descripción |
| --- | --- | --- |
| `LIFEOS_APP_NAME` | `LifeOS` | Nombre visible de la app |
| `LIFEOS_DB_URL` | `sqlite:///<ruta de la app>/lifeos.db` | URL de SQLAlchemy |
| `LIFEOS_DEBUG` | `0` | `1` activa el echo SQL |
| `LIFEOS_VIEW` | `browser` / `desktop` | Modo de ventana de Flet |

La base de datos se guarda junto al ejecutable (empaquetado) o en la raíz del repositorio (desde fuente), sin depender del directorio desde el que se lance la app.

## Pruebas

```bash
python -m pytest -v
```

Las pruebas usan su propia base de datos (`test_lifeos.db`), recrean las tablas antes de cada prueba y se niegan a ejecutarse contra otra base de datos, por lo que nunca tocan `lifeos.db`.

## Empaquetado

El archivo `LifeOS.spec` está versionado para builds reproducibles:

```bash
pyinstaller LifeOS.spec
```

El ejecutable se genera en `dist/`.

Las releases se construyen y publican automáticamente con GitHub Actions al empujar un tag `v*` (`.github/workflows/release-windows.yml`). El workflow compila el `.exe` en Windows, calcula su SHA-256 y lo adjunta a la release correspondiente.

## Estado actual

La estructura modular, la capa de servicios, la persistencia y las pantallas principales están implementadas. La versión `0.2.0` añade la interfaz responsiva y componentes de layout reutilizables. Los proveedores de IA son ejemplos locales: aún no realizan llamadas reales a APIs externas.
