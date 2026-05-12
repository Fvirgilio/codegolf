import sys
import os
from io import StringIO

def check_win(t, p):
    lineas = [(0,1,2), (3,4,5), (6,7,8), (0,3,6), (1,4,7), (2,5,8), (0,4,8), (2,4,6)]
    return any(t[a] == t[b] == t[c] == p for a,b,c in lineas)

def obtener_ganador(t):
    if check_win(t, 'X'): return 'X'
    if check_win(t, 'O'): return 'O'
    return '-'

def generar_tableros_reales():
    validos = set()
    def jugar(tablero, turno):
        validos.add(tablero)
        if check_win(tablero, 'X') or check_win(tablero, 'O'): return
        for i in range(9):
            if tablero[i] == ' ':
                jugar(tablero[:i] + turno + tablero[i+1:], 'O' if turno == 'X' else 'X')
    jugar(' ' * 9, 'X')
    return validos

def evaluar_solucion(ruta_archivo):
    # Intentar leer el código desde el archivo proporcionado
    try:
        with open(ruta_archivo, 'r', encoding='utf-8') as f:
            codigo = f.read().strip()
    except FileNotFoundError:
        print(f"❌ Error: No se encontró el archivo '{ruta_archivo}'")
        return
    except Exception as e:
        print(f"❌ Error al leer el archivo: {e}")
        return

    bytes_len = len(codigo.encode('utf-8'))
    print(f"=== ANÁLISIS DE CÓDIGO ===")
    print(f"📄 Archivo: {ruta_archivo}")
    print(f"📏 Longitud: {bytes_len} bytes\n")

    tableros_validos = generar_tableros_reales()
    print(f"✅ Evaluando {len(tableros_validos)} tableros legales...\n")
    
    fallos = []
    
    # Guardamos el sys.stdout y sys.argv originales para restaurarlos al final
    stdout_original = sys.stdout
    argv_original = sys.argv.copy()

    for tablero in tableros_validos:
        esperado = obtener_ganador(tablero)
        salida_capturada = StringIO()
        sys.stdout = salida_capturada
        
        # Inyectamos el tablero con saltos de línea (\n) tal como lo espera tu código
        tablero_con_saltos = f"{tablero[0:3]}\n{tablero[3:6]}\n{tablero[6:9]}"
        
        # Sobrescribimos sys.argv simulando la ejecución en Code Golf
        sys.argv = ['golf.py', tablero_con_saltos]
        
        try:
            exec(codigo, {})
            resultado = salida_capturada.getvalue().strip()
            
            if resultado != esperado:
                fallos.append((tablero, esperado, resultado))
                
        except Exception as e:
            sys.stdout = stdout_original
            sys.argv = argv_original
            print(f"❌ Error de ejecución con el tablero '{tablero}': {e}")
            return
            
        finally:
            sys.stdout = stdout_original
            
        if len(fallos) >= 10:
            break

    # Restaurar sys.argv a su estado original después de la evaluación
    sys.argv = argv_original

    if not fallos:
        print("🏆 ¡Solucion Valida!")
    else:
        print("❌ Aún hay discrepancias:\n")
        print(f"{'TABLERO':<12} | {'ESPERADO':<10} | {'TU SALIDA':<10}")
        print("-" * 40)
        for t, esp, res in fallos:
            print(f"'{t}'  |     {esp}      |     {res}")

if __name__ == '__main__':
    # Validar que se haya pasado un archivo como argumento
    if len(sys.argv) < 2:
        print("⚠️ Uso: python testerTTT.py <archivo_de_tu_codigo.py>")
        sys.exit(1)
        
    archivo_usuario = sys.argv[1]
    evaluar_solucion(archivo_usuario)
