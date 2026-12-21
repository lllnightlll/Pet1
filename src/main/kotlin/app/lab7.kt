package lab7

import kotlinx.coroutines.*
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import java.util.PriorityQueue

const val QNAME = "/lab7mq"
const val MSGSIZE = 64

data class Message(val data: ByteArray, val prio: Int) : Comparable<Message> {
override fun compareTo(other: Message): Int = other.prio.compareTo(this.prio)
}

class PosixLikeQueue(val maxMsg: Int, val msgSize: Int = MSGSIZE) {
private val mutex = Mutex()
private val queue = PriorityQueue<Message>()
private val waitersSend = ArrayDeque<Pair<Message, CompletableDeferred<Unit>>>()
private val waitersRecv = ArrayDeque<CompletableDeferred<Message>>()
suspend fun send(text: String, prio: Int) {
    val bytes = text.toByteArray(Charsets.UTF_8) + 0 // +1 нулевой байт как в C
    require(bytes.size <= msgSize) { "Message too long (max $msgSize bytes)" }

    val msg = Message(bytes, prio)
    var deferred: CompletableDeferred<Unit>? = null

    mutex.withLock {
        if (waitersRecv.isNotEmpty()) {
            waitersRecv.removeFirst().complete(msg)
        } else if (queue.size < maxMsg) {
            queue.add(msg)
        } else {
            deferred = CompletableDeferred()
            waitersSend.addLast(msg to deferred!!)
        }
    }
    deferred?.await()
}

suspend fun receive(): Message {
    var deferred: CompletableDeferred<Message>? = null
    var immediateMsg: Message? = null

    mutex.withLock {
        if (queue.isNotEmpty()) {
            immediateMsg = queue.poll()
            if (waitersSend.isNotEmpty()) {
                val (nextMsg, sendDef) = waitersSend.removeFirst()
                queue.add(nextMsg)
                sendDef.complete(Unit)
            }
        } else {
            deferred = CompletableDeferred()
            waitersRecv.addLast(deferred!!)
        }
    }
    return immediateMsg ?: deferred!!.await()
}

suspend fun showAttr(tag: String) = mutex.withLock {
    println("￼{queue.size} " +
            "sendwait=￼{waitersRecv.size}")
}
}

fun main() = runBlocking<Unit> {
var mq: PosixLikeQueue? = null
fun openQueue(create: Boolean, maxMsg: Int): PosixLikeQueue {
    if (mq == null) {
        if (!create) error("mq_open: очередь $QNAME не существует")
        mq = PosixLikeQueue(maxMsg)
    }
    return mq!!
}

println("Введите команду: send | recv | empty | fill | take | clean | exit")

withContext(Dispatchers.IO) {
    while (isActive) {
        val cmd = readlnOrNull()?.trim() ?: break
        if (cmd == "exit") break

        this@runBlocking.launch {
            runCatching {
                when (cmd) {
                    "clean" -> {
                        mq = null
                        println("clean: $QNAME removed")
                    }
                    "send" -> {
                        val q = openQueue(create = true, maxMsg = 4)
                        q.showAttr("before send")
                        q.send("hello from creator", 0)
                        q.showAttr("after send")
                        println("send: closed, message stays in the queue")
                    }
                    "recv" -> {
                        val q = openQueue(create = false, maxMsg = 4)
                        q.showAttr("before recv")
                        println("recv: waiting")
                        val msg = q.receive()
                        val text = msg.data.dropLast(1).toByteArray().toString(Charsets.UTF_8)
                        println("recv ${msg.data.size} bytes, prio ${msg.prio}: $text")
                        q.showAttr("after recv")
                        mq = null
                        println("recv: closed and unlinked")
                    }
                    "empty" -> {
                        mq = PosixLikeQueue(maxMsg = 4)
                        mq!!.showAttr("empty")
                        println("empty: queue exists, no messages")
                    }
                    "fill" -> {
                        mq = PosixLikeQueue(maxMsg = 1)
                        val q = mq!!
                        q.send("slot-1", 0)
                        q.showAttr("full")
                        println("fill: second send will suspend (введите 'take' для разблокировки)")
                        q.send("slot-2", 1)
                        println("fill: second send finished")
                    }
                    "take" -> {
                        val q = openQueue(create = false, maxMsg = 1)
                        val msg = q.receive()
                        val text = msg.data.dropLast(1).toByteArray().toString(Charsets.UTF_8)
                        println("recv ${msg.data.size} bytes, prio ${msg.prio}: $text")
                        q.showAttr("after take")
                    }
                    else -> println("unknown mode: $cmd")
                }
            }.onFailure { println("Ошибка: ${it.message}") }
        }
    }
}
}