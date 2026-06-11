from kurzt_guiado import main_1 
from kurzt_algoritmo_busqueda import main_2 
from kurzt_bayes_guiado import main_3 
from kurtz_bayes_algoritmo_busqueda import main_4
if __name__ == "__main__":
    print(f'Existen cuatro modos de juego: Guiado, Algoritmo busqueda, Bayes guiado, Bayes algoritmo')
    opcion = input("Introduce que juego quiero jugar: G (Guiado) / A (Algoritmo busqueda) / B (Bayes) / BA (Bayes algoritmo)")
    if opcion == "G": 
        main_1()
    elif opcion == "A": 
        main_2()
    elif opcion == "B": 
        main_3()
    elif opcion == "BA": 
        main_4()
    else: 
        print(f'No tenemos aun esa opcion de juego')
    