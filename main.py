from lexer import AnalizadorLexico, ErrorLexico

def main():
    try:
        # Leer el archivo de entrada
        with open("ejemplo.txt", "r", encoding="utf-8") as f:
            codigo = f.read()

        # Crear analizador léxico
        analizador = AnalizadorLexico(codigo)

        # Abrir archivo de salida
        with open("tokens.txt", "w", encoding="utf-8") as salida:
            for token in analizador.tokens():
                # Mostrar en consola
                print(f"{token.tipo}: {token.valor}")
                # Guardar en archivo
                salida.write(f"{token.tipo}: {token.valor}\n")

        print("\n ✅ Análisis léxico completado. Tokens guardados en 'tokens.txt'.")

    except FileNotFoundError:
        print("Error: No se encontró el archivo 'ejemplo.txt'.")
    except ErrorLexico as e:
        print(f"Error léxico: {e}")
    except Exception as e:
        print(f"Error inesperado: {e}")


if __name__ == "__main__":
    main()
