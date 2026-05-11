import org.gradle.api.tasks.Delete

plugins {
    id("com.android.application")
    kotlin("android")
    id("com.chaquo.python")
}

val repoRoot = file("$projectDir/../../../")

tasks.register<Delete>("cleanSyncedPython") {
    listOf("kis_core", "event_store", "addons", "ast_mobile", "gui_desktop").forEach {
        delete(file("$projectDir/src/main/python/$it"))
    }
}

tasks.register<Copy>("syncPythonPackages") {
    dependsOn("cleanSyncedPython")
    duplicatesStrategy = DuplicatesStrategy.INCLUDE
    val pyRoot = file("$projectDir/src/main/python")
    into(pyRoot)
    fun pkg(name: String) {
        from("$repoRoot/packages/$name") {
            into(name)
            exclude("**/__pycache__/**", "**/*.pyc")
        }
    }
    pkg("kis_core")
    pkg("event_store")
    pkg("addons")
    pkg("ast_mobile")
    pkg("gui_desktop")
}

tasks.named("preBuild") {
    dependsOn("syncPythonPackages")
}
tasks.matching { it.name.matches(Regex("merge.*PythonSources")) }.configureEach {
    dependsOn("syncPythonPackages")
}

android {
    namespace = "org.autostocktrading.shell"
    compileSdk = 34

    defaultConfig {
        applicationId = "org.autostocktrading.shell"
        minSdk = 26
        targetSdk = 34
        versionCode = 112
        versionName = (project.findProperty("versionName") as String?) ?: "0.1.12"
        ndk {
            abiFilters += listOf("arm64-v8a", "x86_64")
        }
    }
    buildTypes {
        release {
            isMinifyEnabled = false
        }
        debug {
            isMinifyEnabled = false
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    buildFeatures {
        viewBinding = false
        compose = false
    }
}

chaquopy {
    defaultConfig {
        version = "3.12"
        pip {
            install("anyio<4.12")
            install("pycparser<3")
            install("httpx>=0.27")
            install("cryptography>=42")
            install("eval-type-backport>=0.2.2")
        }
    }
}

dependencies {
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("androidx.webkit:webkit:1.11.0")
    testImplementation("junit:junit:4.13.2")
}
