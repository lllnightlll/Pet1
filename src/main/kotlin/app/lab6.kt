package lab6

import kotlinx.coroutines.*
import kotlinx.coroutines.channels.Channel

const val N = 4

fun main() = runBlocking<Unit> {
    println("Начало примера с производителем и потребителем...")

    val channel = Channel<Int>()

    launch {
        println("Это корутина-производитель...")
        for (i in 1..N) {
            delay(1000L)
            println("Производитель: получил данные от h/w")
            channel.send(i)
        }
    }

    launch {
        println("Это корутина-потребитель...")
        repeat(N) {
            val sample = channel.receive()
            println("Потребитель: получил данные от производителя $sample")
        }
    }
}