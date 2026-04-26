# SOP: Operación y Uso del Chatbot Hey Banco (HAVI)

## 1. Propósito
Este Procedimiento Operativo Estándar (SOP) detalla los pasos necesarios para instalar, configurar y operar el Chatbot "HAVI" diseñado para la interfaz de Hey Banco. El sistema utiliza FastAPI para el backend, Gemini 2.5 Flash para la inteligencia artificial y un modelo SVM local para clasificación de intenciones.

---

## 2. Requisitos Previos
Antes de comenzar, asegúrese de tener instalado:
*   **Python 3.10 o superior**
*   **Git**
*   **Editor de código (Recomendado: VS Code)**
*   **API Key de Google Gemini** (Obtenida en Google AI Studio)

---

## 3. Guía Paso a Paso (ABC)

### A. Clonación e Instalación
1.  **Clonar el repositorio:**
    ```powershell
    git clone <url-del-repositorio>
    cd llm
    ```
2.  **Crear y activar entorno virtual:**
    ```powershell
    python -m venv venv
    # En Windows:
    .\venv\Scripts\activate
    # En macOS/Linux:
    source venv/bin/activate
    ```
3.  **Instalar dependencias:**
    ```powershell
    pip install -r requirements.txt
    ```

### B. Configuración de Variables de Entorno
1.  En la raíz del proyecto, asegúrese de que exista un archivo llamado `.env`.
2.  Agregue su clave de API:
    ```env
    GEMINI_API_KEY=tu_clave_aqui_sin_comillas
    ```

### C. Ejecución del Software
1.  **Iniciar el servidor:**
    ```powershell
    uvicorn llm:app --reload
    ```
2.  **Acceder a la aplicación:**
    *   Abra su navegador en: `http://127.0.0.1:8000/login`
    *   Ingrese cualquier nombre de usuario (ej. `admin`) para iniciar sesión.

---

## 4. Descripción de Componentes (¿Qué hace cada cosa?)

### 📂 Estructura del Proyecto
*   **`llm.py`**: El cerebro del backend. Maneja las rutas de FastAPI, conecta con la IA de Gemini y procesa la lógica de clasificación de mensajes.
*   **`static/`**: Contiene la interfaz de usuario.
    *   `login.html`: Pantalla de entrada. Captura el nombre para personalizar la experiencia.
    *   `index.html`: Dashboard principal estilo "Hey Banco" que aloja el chatbot.
    *   `chat.html`: Una versión independiente del componente de chat, útil para pruebas de diseño o integraciones específicas.
*   **`img/` o `static/img/`**: Almacena los recursos visuales como el avatar de HAVI.
*   **`modelo/`**: Contiene los archivos `.pkl` del modelo local (SVM y Vectorizador) que permiten clasificar las preguntas frecuentes sin consultar la nube.

### 🤖 Funcionalidades del Chatbot
*   **HAVI Trigger**: Botón circular multicolor en el footer que abre/cierra el asistente.
*   **Personalización**: Saluda al usuario por el nombre ingresado en el login.
*   **Borrado de Chat (✖)**: Permite limpiar la conversación actual previa confirmación.
*   **Minimizar (−)**: Oculta el chat sin borrar los mensajes.
*   **Botón de Audio (🎤)**: Placeholder visual para futuras implementaciones de voz.

---

## 5. Solución de Problemas Comunes
*   **Error 500 en /chat**: Verifique que la `GEMINI_API_KEY` sea correcta y que tenga conexión a internet.
*   **Imágenes no cargan**: Asegúrese de que la ruta en el HTML coincida con la ruta montada en `llm.py` (ej. `/img/img-havi.png`).
*   **Redirección infinita**: Si se queda atrapado entre `/` y `/login`, limpie el `localStorage` de su navegador.

---
**Autor:** GitHub Copilot  
**Versión:** 1.1.0  
**Fecha:** 26 de Abril, 2026
