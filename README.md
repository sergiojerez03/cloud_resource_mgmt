# Sistema de Gestión de Recursos en la Nube (Cloud Resource Management)

Este proyecto es una simulación de un sistema distribuido para la gestión de recursos en la nube, diseñado como un mini-proyecto para el curso de **Arquitectura de Software**. El prototipo demuestra la aplicación de patrones de diseño avanzados y el manejo de concurrencia en un entorno distribuido.

## 🚀 Cómo Ejecutar el Proyecto

Para iniciar la simulación, simplemente ejecuta el archivo principal desde tu terminal:

```bash
python main.py
```

### Requisitos
- **Python 3.x**: El proyecto fue desarrollado en Python puro y no requiere de bibliotecas externas adicionales.

---

## 🛠️ Arquitectura y Patrones de Diseño

El sistema implementa cuatro patrones de diseño fundamentales para garantizar robustez y escalabilidad:

1.  **Proxy (APIGateway)**: Gestiona la seguridad perimetral, validando tokens JWT y aplicando límites de velocidad (Rate Limiting) antes de procesar cualquier solicitud.
2.  **Mediator (ResourceManager)**: Centraliza la orquestación entre la creación de recursos y la ejecución en los nodos, eliminando el acoplamiento directo entre componentes.
3.  **Factory Method (ResourceFactory)**: Encapsula la lógica de creación de diferentes tipos de recursos (VM, Storage, Network) permitiendo extender el sistema fácilmente.
4.  **Observer (MonitorService)**: Proporciona monitoreo asíncrono, permitiendo que el sistema reaccione instantáneamente a fallos o cambios de estado en los nodos de trabajo.

---

## 📂 Estructura del Proyecto

- `main.py`: Punto de entrada que lanza la simulación y las solicitudes concurrentes.
- `patterns/`: Contiene la implementación de los patrones (Proxy, Mediator, Factory, Observer).
- `nodes/`: Implementación de los `WorkerNodes` que manejan hilos de ejecución reales.
- `models/`: Definiciones de los recursos del sistema (VM, Storage, etc.).
- `utils/`: Utilidades para el logging visual y formateo de la consola.

---

## 📊 Qué Observar en la Ejecución

Al ejecutar `python main.py`, verás una terminal interactiva con logs de colores:
*   **Log Magenta**: Actividad del Proxy (Validación y Seguridad).
*   **Log Cyan**: Actividad del Mediator (Coordinación de Recursos).
*   **Log Verde**: Actividad de la Factory (Creación de Recursos).
*   **Log Amarillo**: Actividad del Observer (Eventos de Monitoreo y Fallos).

Al finalizar, se mostrará un resumen del estado de los nodos y el tiempo total de la simulación.
