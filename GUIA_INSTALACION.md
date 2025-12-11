# 📘 Guía de Instalación y Solución de Problemas

## Aplicación Web Streamlit para Transparent Background

Esta guía documenta la instalación, configuración y solución de problemas para la aplicación web Streamlit de **Transparent Background**.

---

## 📑 Tabla de Contenidos

1. [Cambios Realizados](#cambios-realizados)
2. [Requisitos del Sistema](#requisitos-del-sistema)
3. [Instalación Paso a Paso](#instalación-paso-a-paso)
4. [Solución de Problemas](#solución-de-problemas)
5. [Uso de la Aplicación](#uso-de-la-aplicación)
6. [Archivos Modificados](#archivos-modificados)

---

## 🔧 Cambios Realizados

### 1. Nueva Aplicación Streamlit (`app.py`)

Se ha creado una moderna interfaz web con Streamlit que incluye:

- **Interfaz intuitiva** con tema oscuro personalizado
- **Carga de imágenes** mediante drag & drop
- **Configuración avanzada** con opciones desplegables
- **Procesamiento en tiempo real** con barra de progreso
- **Descarga directa** de resultados en múltiples formatos
- **Visualización lado a lado** de imagen original y resultado

### 2. Corrección de Compatibilidad NumPy

**Problema identificado:**
- PyTorch 2.2.2 requiere NumPy < 2.0
- Albumentations >= 2.0 fuerza NumPy >= 2.0
- Este conflicto causaba el error: `RuntimeError: Numpy is not available`

**Solución implementada:**
- Forzar instalación de NumPy 1.26.4
- Ajustar versiones de OpenCV y Albumentations
- Modificar `transparent_background/modules/layers.py` para especificar dtype explícitamente

### 3. Corrección en `layers.py`

**Archivo:** `transparent_background/modules/layers.py`

**Cambio realizado:**
```python
# ANTES (líneas 63-70):
class Transition:
    def __init__(self, k=3):
        self.kernel = torch.tensor(cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))).float()  # ❌ Error
        # Evita fallo "Could not infer dtype of numpy.uint8" con NumPy≥2
        self.kernel = torch.tensor(
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)),
            dtype=torch.float32,
        )

# DESPUÉS (líneas 63-69):
class Transition:
    def __init__(self, k=3):
        # Evita fallo "Could not infer dtype of numpy.uint8" con NumPy≥2
        self.kernel = torch.tensor(
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)),
            dtype=torch.float32,  # ✅ dtype explícito
        )
```

**Razón:** Con NumPy 2.0+, PyTorch no puede inferir automáticamente el dtype de arrays uint8.

### 4. Actualización de `requirements.txt`

Se agregó `requirements.txt` para facilitar la instalación:

```txt
# Framework Web
streamlit>=1.28.0

# Deep Learning
torch>=1.7.1
torchvision>=0.8.2

# Computer Vision
opencv-python>=4.6.0.66,<4.8.0.0
kornia>=0.5.4
pymatting>=1.1.13

# Procesamiento de Imágenes
# IMPORTANTE: albumentations se instala con numpy 2.x, pero luego forzamos numpy 1.26.4
albumentations>=1.3.0,<2.0.0
timm>=0.9.0

# Utilidades
tqdm>=4.64.1
gdown>=4.5.4
wget>=3.2
easydict>=1.10
pyyaml>=6.0

# NumPy - DEBE instalarse al final con --force-reinstall --no-deps
# Comando: pip install "numpy==1.26.4" --force-reinstall --no-deps
numpy==1.26.4

# Paquete Principal
transparent-background>=1.3.4
```

---

## 💻 Requisitos del Sistema

### Software
- **Python**: 3.11.x (recomendado) o 3.9+
- **pip**: 24.0 o superior
- **Git** (opcional, para clonar el repositorio)

### Hardware
- **GPU**: NVIDIA con soporte CUDA 11.8 (recomendado para mejor rendimiento)
- **CPU**: Compatible pero más lento
- **RAM**: Mínimo 8GB, recomendado 16GB
- **Espacio en disco**: ~5GB para modelos y dependencias

---

## 📦 Instalación Paso a Paso

### Opción 1: Instalación con GPU (CUDA 11.8)

```bash
# 1. Crear entorno virtual
python -m venv env_gpu

# 2. Activar entorno
# En Windows Git Bash:
source env_gpu/Scripts/activate
# En Windows CMD:
env_gpu\Scripts\activate.bat
# En Linux/Mac:
source env_gpu/bin/activate

# 3. Actualizar pip
python -m pip install --upgrade pip

# 4. Instalar PyTorch con CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# 5. Instalar dependencias
pip install -r requirements.txt

# 6. ⚠️ IMPORTANTE: Forzar NumPy 1.26.4
pip install "numpy==1.26.4" --force-reinstall --no-deps

# 7. Verificar instalación
python -c "import numpy; import torch; print(f'NumPy: {numpy.__version__}'); print(f'PyTorch: {torch.__version__}'); print('✓ Todo OK!')"
```

### Opción 2: Instalación solo CPU

```bash
# 1. Crear entorno virtual
python -m venv env_cpu

# 2. Activar entorno
source env_cpu/Scripts/activate  # Git Bash
# o
env_cpu\Scripts\activate.bat  # CMD

# 3. Instalar PyTorch CPU
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Forzar NumPy 1.26.4
pip install "numpy==1.26.4" --force-reinstall --no-deps
```

### Verificación de la Instalación

```bash
# Verificar versiones
python -c "
import numpy
import torch
import cv2
import streamlit
print(f'✓ NumPy: {numpy.__version__}')
print(f'✓ PyTorch: {torch.__version__}')
print(f'✓ OpenCV: {cv2.__version__}')
print(f'✓ Streamlit: {streamlit.__version__}')
print('\\n¡Instalación exitosa!')
"
```

---

## 🚀 Uso de la Aplicación

### Iniciar la Aplicación

```bash
# 1. Activar el entorno (si no está activado)
source env_gpu/Scripts/activate  # Git Bash
# o
env_gpu\Scripts\activate.bat  # CMD

# 2. Ejecutar Streamlit
streamlit run app.py

# 3. La aplicación se abrirá en http://localhost:8501
```

### Funcionalidades Principales

#### 1. Carga de Imágenes
- Arrastra y suelta una imagen
- O usa el botón "Browse files"
- Formatos soportados: PNG, JPG, JPEG, WEBP

#### 2. Configuración Básica
- **Modo del Modelo**: 
  - `base`: Mayor calidad, más lento
  - `fast`: Menor calidad, más rápido
  - `base-nightly`: Versión experimental

- **Tipo de Salida**:
  - `RGBA`: Fondo transparente
  - `Mapa`: Solo la máscara
  - `Green Screen`: Fondo verde
  - `White`: Fondo blanco
  - `Blur`: Desenfoque del fondo
  - `Overlay`: Superposición visual

#### 3. Configuración Avanzada
- **Dispositivo**: CUDA (GPU) o CPU
- **Modo de Redimensionado**: Estático o Dinámico
- **JIT**: Optimización con TorchScript
- **Umbral**: Control fino del recorte
- **Invertir**: Remover el primer plano en lugar del fondo

#### 4. Procesamiento y Descarga
- Presiona "🚀 PROCESAR IMAGEN"
- Espera el procesamiento (con barra de progreso)
- Descarga directamente desde el botón de descarga

---

## 🔍 Solución de Problemas

### Error: "Numpy is not available"

**Síntoma:**
```
RuntimeError: Numpy is not available
```

**Causa:** Conflicto entre NumPy 2.x y PyTorch.

**Solución:**
```bash
# Asegúrate de estar en el entorno correcto
source env_gpu/Scripts/activate

# Forzar NumPy 1.26.4
pip install "numpy==1.26.4" --force-reinstall --no-deps

# Reinstalar PyTorch compatible
pip install torch==2.2.2+cu118 torchvision==0.17.2+cu118 --index-url https://download.pytorch.org/whl/cu118

# Verificar
python -c "import numpy; import torch; print(f'NumPy: {numpy.__version__}'); print(f'PyTorch: {torch.__version__}')"
```

### CUDA no aparece en el selector de dispositivo

**Síntoma:**
- En la app Streamlit, el dropdown de dispositivo solo muestra `auto (detect)` y `cpu`.

**Causa:**
- `torch.cuda.is_available()` devuelve `False` en el entorno activo.

**Solución:**
```bash
# 1) Activar el entorno GPU correcto
cd /c/Users/Miguel/Documents/Code/transparent-background
source env_gpu/Scripts/activate   # Git Bash
# o
env_gpu\Scripts\activate.bat      # CMD

# 2) Verificar CUDA en PyTorch
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"

# 3) Si es False, reinstalar PyTorch CUDA 11.8
pip install torch==2.2.2+cu118 torchvision==0.17.2+cu118 torchaudio==2.2.2+cu118 --index-url https://download.pytorch.org/whl/cu118

# 4) Relanzar la app
streamlit run app.py
```

**Opcional (multi-GPU):**
Si quieres listar todas las GPU en el selector, en `app.py` reemplaza la lista de dispositivos por:
```python
device_list = ["auto (detect)", "cpu"]
if torch.cuda.is_available():
    device_list += [f"cuda:{i}" for i in range(torch.cuda.device_count())]
```

### Error: "Could not infer dtype of numpy.uint8"

**Síntoma:**
```
RuntimeError: Could not infer dtype of numpy.uint8
```

**Causa:** El archivo `layers.py` intenta crear tensores sin especificar dtype.

**Solución:** Ya corregido en `transparent_background/modules/layers.py`. Si persiste:

```bash
# Verificar que el archivo esté modificado
grep -A 5 "class Transition:" transparent_background/modules/layers.py
```

### Error: Streamlit no inicia

**Síntoma:**
```
streamlit: command not found
```

**Solución:**
```bash
# Opción 1: Asegurarse de que el entorno está activado
source env_gpu/Scripts/activate
streamlit run app.py

# Opción 2: Usar la ruta completa
env_gpu/Scripts/streamlit.exe run app.py
```

### Advertencia: "Failed to initialize NumPy: _ARRAY_API not found"

**Síntoma:**
```
UserWarning: Failed to initialize NumPy: _ARRAY_API not found
```

**Solución:** Esta es solo una advertencia, pero indica conflicto de versiones.

```bash
# Limpiar caché de pip
pip cache purge

# Reinstalar desde cero
pip uninstall numpy torch torchvision -y
pip install torch==2.2.2+cu118 torchvision==0.17.2+cu118 --index-url https://download.pytorch.org/whl/cu118
pip install "numpy==1.26.4" --force-reinstall --no-deps
```

### Puerto 8501 ocupado

**Síntoma:**
```
Error: Port 8501 is already in use
```

**Solución:**
```bash
# Opción 1: Usar otro puerto
streamlit run app.py --server.port 8502

# Opción 2: Cerrar la instancia anterior
# En Windows:
taskkill /F /IM streamlit.exe
# En Linux/Mac:
pkill -f streamlit
```

### Modelo no descarga automáticamente

**Síntoma:**
```
Error downloading checkpoint
```

**Solución:**
```bash
# Descargar manualmente y configurar
mkdir -p ~/.transparent-background
# Editar ~/.transparent-background/config.yaml
# Ver sección "Configuration" en README.md principal
```

### Error de memoria GPU

**Síntoma:**
```
CUDA out of memory
```

**Solución:**
```bash
# Opción 1: Usar CPU
# En la app, seleccionar "CPU" en configuración

# Opción 2: Usar modo "fast"
# En la app, seleccionar modo "fast"

# Opción 3: Procesar imágenes más pequeñas
# Redimensionar antes de subir
```

---

## 📝 Archivos Modificados

### Nuevos Archivos
1. **`app.py`** - Aplicación Streamlit principal
2. **`requirements.txt`** - Dependencias del proyecto
3. **`GUIA_INSTALACION.md`** - Esta guía
4. **`.streamlit/config.toml`** - Configuración de Streamlit (tema oscuro)

### Archivos Modificados
1. **`transparent_background/modules/layers.py`**
   - Línea 65-70: Corregido dtype explícito en `Transition.__init__`
   
2. **`README.md`**
   - Agregada sección sobre la aplicación Streamlit

---

## 🎯 Comandos Rápidos de Referencia

### Instalación completa (GPU)
```bash
python -m venv env_gpu
source env_gpu/Scripts/activate
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
pip install "numpy==1.26.4" --force-reinstall --no-deps
```

### Ejecutar aplicación
```bash
source env_gpu/Scripts/activate
streamlit run app.py
```

### Verificar instalación
```bash
python -c "import numpy, torch, streamlit; print(f'✓ NumPy {numpy.__version__}\\n✓ PyTorch {torch.__version__}\\n✓ Streamlit {streamlit.__version__}')"
```

### Solución rápida de problemas
```bash
# Reinstalar NumPy correcto
pip install "numpy==1.26.4" --force-reinstall --no-deps

# Verificar entorno
python -c "import sys; print(sys.executable)"

# Listar paquetes instalados
pip list | grep -E "numpy|torch|streamlit"
```

---

## 📞 Soporte Adicional

Si encuentras otros problemas:

1. **Verificar versiones instaladas:**
   ```bash
   pip list | grep -E "numpy|torch|opencv|streamlit|albumentations"
   ```

2. **Revisar logs de Streamlit:**
   - Los errores aparecen en la terminal donde ejecutaste `streamlit run app.py`

3. **Limpiar caché de Streamlit:**
   ```bash
   streamlit cache clear
   ```

4. **Reinstalación limpia:**
   ```bash
   # Eliminar entorno y empezar de nuevo
   deactivate
   rm -rf env_gpu
   # Seguir pasos de instalación desde el inicio
   ```

---

## ✅ Checklist de Verificación

Antes de reportar un problema, verifica:

- [ ] El entorno virtual está activado
- [ ] NumPy es versión 1.26.4
- [ ] PyTorch es versión 2.2.2+cu118 (o compatible)
- [ ] El archivo `layers.py` tiene la corrección aplicada
- [ ] Streamlit está instalado y es versión >= 1.28.0
- [ ] El puerto 8501 está disponible
- [ ] Tienes suficiente RAM/VRAM disponible

---

## 🎉 ¡Listo!

Ahora deberías tener una instalación completamente funcional de la aplicación Streamlit para Transparent Background.

**¡Disfruta removiendo fondos de tus imágenes con facilidad!** 🚀✨

---

*Última actualización: Noviembre 2025*
*Versión del documento: 1.0*

