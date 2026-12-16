package ai.nodemode.formext

import android.app.Application

class FormextApp : Application() {
    val engine: Engine by lazy { Engine(this) }
}
