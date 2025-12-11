# 📋 Changelog

Todos los cambios notables en este proyecto serán documentados en este archivo.

---

## [1.0.0] - 2025-11-27

### ✨ Nuevas Características

#### Aplicación Web Streamlit
- **Nueva interfaz web moderna** construida con Streamlit
- **Tema oscuro personalizado** para mejor experiencia de usuario
- **Carga de imágenes drag & drop** con soporte para múltiples formatos
- **Panel de configuración avanzada** con todas las opciones del modelo
- **Procesamiento en tiempo real** con indicadores de progreso
- **Descarga directa** de resultados procesados
- **Visualización comparativa** lado a lado (original vs. resultado)
- **Información contextual** con tooltips y explicaciones

#### Características de la App
- ✅ Modo de modelo seleccionable (base/fast/base-nightly)
- ✅ Múltiples tipos de salida (RGBA, mapa, green screen, white, blur, overlay)
- ✅ Selección de dispositivo (CUDA/CPU)
- ✅ Configuración de redimensionado (estático/dinámico)
- ✅ Optimización JIT opcional
- ✅ Control de umbral con slider
- ✅ Opción de inversión de resultado
- ✅ Información de archivo y dimensiones
- ✅ Tiempo de procesamiento mostrado

### 🐛 Correcciones de Errores

#### Compatibilidad NumPy 2.x
- **Problema:** Error `RuntimeError: Numpy is not available` al procesar imágenes
- **Causa:** Conflicto entre PyTorch 2.2.2 (requiere NumPy < 2.0) y Albumentations 2.x (requiere NumPy >= 2.0)
- **Solución:** 
  - Forzar instalación de NumPy 1.26.4
  - Ajustar versiones de dependencias en `requirements.txt`
  - Documentar proceso de instalación específico

#### Error dtype en layers.py
- **Problema:** Error `RuntimeError: Could not infer dtype of numpy.uint8`
- **Causa:** PyTorch no puede inferir automáticamente el dtype de arrays NumPy uint8 con NumPy 2.x
- **Solución:** Especificar explícitamente `dtype=torch.float32` en la creación del tensor
- **Archivo modificado:** `transparent_background/modules/layers.py` líneas 63-69

```python
# Antes
self.kernel = torch.tensor(cv2.getStructuringElement(...)).float()

# Después  
self.kernel = torch.tensor(
    cv2.getStructuringElement(...),
    dtype=torch.float32  # dtype explícito
)
```

### 📦 Dependencias

#### Nuevas Dependencias
```
streamlit>=1.28.0
```

#### Versiones Actualizadas
```
numpy==1.26.4 (forzado, previamente 2.0.0)
opencv-python>=4.6.0.66,<4.8.0.0 (restringido para compatibilidad)
albumentations>=1.3.0,<2.0.0 (restringido para compatibilidad)
timm>=0.9.0 (actualizado desde 1.0.3)
```

#### Versiones PyTorch (CUDA 11.8)
```
torch==2.2.2+cu118
torchvision==0.17.2+cu118
torchaudio==2.2.2+cu118
```

### 📝 Documentación

#### Nuevos Documentos
- **`GUIA_INSTALACION.md`** - Guía completa de instalación y solución de problemas
- **`CHANGELOG.md`** - Este archivo
- **`requirements.txt`** - Lista de dependencias del proyecto
- **`.streamlit/config.toml`** - Configuración de tema personalizado

#### Documentos Actualizados
- **`README.md`** - Agregada sección sobre la aplicación Streamlit

### 🔧 Archivos Modificados

#### Código Fuente
1. **`transparent_background/modules/layers.py`**
   - Clase `Transition.__init__()` (líneas 63-69)
   - Especificación explícita de dtype en torch.tensor()

#### Configuración
1. **`.streamlit/config.toml`** (nuevo)
   - Tema oscuro personalizado
   - Colores: #1E1E1E (fondo), #7C3AED (primario), #C084FC (secundario)

### 🚀 Mejoras

#### Experiencia de Usuario
- Interfaz moderna y responsive
- Tema oscuro que reduce fatiga visual
- Tooltips informativos en todas las opciones
- Mensajes de estado claros durante el procesamiento
- Notificaciones toast para feedback inmediato

#### Rendimiento
- Caché de modelo con `@st.cache_resource` para evitar recargas
- Optimización de memoria con gestión adecuada de recursos
- Soporte para procesamiento GPU (CUDA) y CPU

#### Estabilidad
- Manejo robusto de errores con try-catch
- Mensajes de error descriptivos
- Validación de entrada de imágenes
- Gestión correcta de dependencias

### 🔄 Proceso de Migración

Para usuarios existentes:

```bash
# 1. Activar entorno
source env_gpu/Scripts/activate

# 2. Instalar Streamlit
pip install streamlit>=1.28.0

# 3. Forzar NumPy correcto
pip install "numpy==1.26.4" --force-reinstall --no-deps

# 4. Reinstalar PyTorch si es necesario
pip install torch==2.2.2+cu118 torchvision==0.17.2+cu118 --index-url https://download.pytorch.org/whl/cu118

# 5. Ejecutar aplicación
streamlit run app.py
```

### ⚠️ Notas Importantes

1. **NumPy 2.x NO es compatible** con PyTorch 2.2.2. Debe usar NumPy 1.26.4.

2. **Entorno virtual recomendado**: Use `env_gpu` para mantener dependencias aisladas.

3. **Orden de instalación crítico**: 
   - Primero PyTorch
   - Luego otras dependencias
   - Finalmente NumPy 1.26.4 con `--force-reinstall --no-deps`

4. **GPU vs CPU**: La aplicación detecta automáticamente CUDA pero permite selección manual.

### 🐛 Problemas Conocidos

1. **Advertencia de NumPy al iniciar**: Puede aparecer un warning sobre `_ARRAY_API` - es seguro ignorarlo.

2. **Primer procesamiento lento**: El primer procesamiento descarga el modelo automáticamente.

3. **Windows - Carpetas temporales**: Al desinstalar NumPy/PyTorch pueden quedar carpetas `~umpy` o `~orch` que deben eliminarse manualmente.

### 🔮 Próximos Pasos

Posibles mejoras futuras:
- [ ] Soporte para procesamiento por lotes
- [ ] Procesamiento de videos en Streamlit
- [ ] Historial de imágenes procesadas
- [ ] Comparación A/B interactiva
- [ ] Exportación en múltiples formatos simultáneos
- [ ] Ajustes de post-procesamiento (brillo, contraste, etc.)
- [ ] API REST para integración con otros servicios
- [ ] Modo de recorte inteligente
- [ ] Previsualización en tiempo real con webcam

---

## Agradecimientos

Gracias a todos los contribuidores y usuarios que han hecho posible este proyecto.

**Enlaces Útiles:**
- [Repositorio Original](https://github.com/plemeri/transparent-background)
- [InSPyReNet Paper](https://github.com/plemeri/InSPyReNet)
- [Streamlit Documentation](https://docs.streamlit.io)

---

*Para más detalles sobre instalación y solución de problemas, consulta `GUIA_INSTALACION.md`*

