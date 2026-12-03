#include <iostream>
#include <conio.h>
#include <thread>
#include <chrono>
#include <mutex>
#include <condition_variable>
#include <random>

using namespace std;

#define RESET   "\033[0m"
#define ROJO    "\033[31m"
#define MAGENTA "\033[35m"
#define CIAN    "\033[36m"
#define AMARILLO "\033[33m"
#define VERDE   "\033[32m"

#define TAM 20

mutex entrada;
condition_variable cv_prod,cv_cons;
int almacen[TAM];
int productos=0;
bool salio=false;
int est_cons=0,est_prod=0;

void limpiarPantalla() {
#ifdef _WIN32
    system("cls");
#else
    system("clear");
#endif
}

void imprimir(){
    while(!salio){
        limpiarPantalla();
        //Mostrar datos
        cout<<VERDE<<"PROGRAMA PRODUCTOR - CONSUMIDOR" << endl; 
        cout<<"Almacen actual:"<<endl;
        for (int i = 0; i < TAM; i++){
        if(almacen[i]){
            cout << "* ";
        }else
            cout<<"_ ";
        }
        cout<<MAGENTA<<"\n\nEstado Productor: ";
        switch (est_prod){
            case 0: cout<<"Dormido"<<endl; break;
            case 1: cout<<"Esperando"<<endl; break;
            case 2: cout<<"Trabajando"<<endl; break;
            default: break;
        }
        cout<<CIAN<<"\nEstado Consumidor: ";
        switch (est_cons){
            case 0: cout<<"Dormido"<<endl; break;
            case 1: cout<<"Esperando"<<endl; break;
            case 2: cout<<"Trabajando"<<endl; break;
            default: break;
        }
        cout << AMARILLO << "\nActualizando";
        for (int i = 0; i < 3; i++)
        {
            cout << ".";
            this_thread::sleep_for(chrono::milliseconds(250));
        }
        
    }
}

void productor(){
    int pos=0;
    random_device rd;
    mt19937 gen(rd());
    uniform_int_distribution<int> distrib(3,6);
    while (!salio){
        est_prod=1;
        int prod=distrib(gen);
        unique_lock<mutex>llave_entrada(entrada);
        cv_prod.wait(llave_entrada, [&]{ return (productos + prod <= TAM) || salio; });
        if(salio)break;
            //entrar a la tienda
        est_prod=2;
        for (int i = 0; i < prod; i++) {
            almacen[pos] = 1; 
            pos = (pos + 1) % TAM; 
        }
        productos+=prod;
        cv_cons.notify_one();    
        this_thread::sleep_for(chrono::seconds(1));
        llave_entrada.unlock();
        est_prod=0;
        uniform_int_distribution<int> distrib_dormir(1,3);
        this_thread::sleep_for(chrono::seconds(distrib_dormir(gen)));
    }
}

void consumidor(){
    int pos=0;
    random_device rd;
    mt19937 gen(rd());
    uniform_int_distribution<int> distrib(3,6);
    while (!salio)
    {
        est_cons=1;
        int prod=distrib(gen);
        unique_lock<mutex>llave_entrada(entrada);
        cv_cons.wait(llave_entrada, [&]{return (productos-prod>=0) || salio;});
        if(salio)break;
        //entrar a la tienda
        est_cons=2;
        for(int i=0;i<prod;i++){
            almacen[pos]=0;
            pos=(pos+1)%TAM;
        }
        productos-=prod;
        cv_prod.notify_one();   
        this_thread::sleep_for(chrono::seconds(1));
        llave_entrada.unlock();
        est_cons=0;
        uniform_int_distribution<int> distrib_dormir(1,3);
        this_thread::sleep_for(chrono::seconds(distrib_dormir(gen)));
    }
}

int main(){
    limpiarPantalla();
    int esc=0;

    thread prod(productor);
    thread cons(consumidor);
    thread pantalla(imprimir);
    do{
        while (!_kbhit()){
            
        }
        esc=_getch();
    } while (esc!=27);
    salio = true;
    cv_prod.notify_all();
    cv_cons.notify_all();
    pantalla.join();
    prod.join();
    cons.join();
    cout<<ROJO<<"\n\nFin del programa"<<RESET<<endl;
}

/*
    Explicacion Codigo:
    main:
    Primero lo que hace el main es crear los hilos de las funciones productor, consumidor e imprimir. Lo hace mediante thread, esto hace que llame a la funcion, pero que esta se ejecute en segundo plano, ademas de que al llamarla no pausa el main, sino que sigue ejecutandose.

    Luego de crear los hilos, el main espera la entrada del usuario de la tecla ESC, la cual equivale a 27 en codigo ASCII

    Luego de recibir la orden de terminacion de programa, activa la bandera salio para avisar a los hilos que terminen su ejecucion, a su vez notifica a las variables de condicion que intenten salir, y por ultimo mediante el metodo join, espera a que termine la ejecucuin de cada hilo, para asi terminar el programa

    hilos productor y consumidor:
    Estas funciones entraran en un ciclo hasta que se active la badera salio en el main, ademas de que estaran repitiendo un ciclo que sera el siguiente:

    1. Avisan que estan en modo de espera, ademas de que generaran un numero de 3 al 6, el cual significara la cantidad de producto que producioeron o que van a consumir.

    2. Use un mutex para evitar que ambos puedan acceder al almacenamiento a la vez, como viene indicado en las instrucciones del programa, un mutex en resumen es como un tipo de candado, donde solo se permite que un hilo entre a la vez, y mientras un hilo no libere el mutex el otro hilo estara esperando a que se libere para poder seguir la ejecucion.

    3. Una vez que hayan entrado usando el mutex, revisaran cuantos productos hay en la tiendo y revisaran si pueden cumplir con su entrega o demanda (Ejemplo: si el consumidor entra a la tiendo queriendo comprar 6 productos pero solo hay 3 disponibles, no cumple su demanda), en caso de no cumplirla, el hilo y el mutex entrara en espera hasta que puedan cumplirla, una vez revisado que puedan cumplir su demanda, avisaran que estan en modo de trabajo, accederan y ejecutaran su funcion en el almacen, una vez terminado, esperaran 1 segundo y liberaran el mutex.

    4. Una vez terminada su tarea los hilos avisaran que estan en modo dormidos y dormiran un tiempo al azar entre 1 a 3 segundos.

    imprimir:
    Este hilo solo se encargara de imprimir la informacion del almacen y del productor y consumidor, esto lo hago en un hilo aparte al main, para que no interfiera con la lectura de tecla de este.
*/