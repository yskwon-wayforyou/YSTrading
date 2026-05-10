plugins {
    id("com.android.application")
    kotlin("android")
}

android {
    namespace = "org.autostocktrading.shell"
    compileSdk = 34

    defaultConfig {
        applicationId = "org.autostocktrading.shell"
        minSdk = 26
        targetSdk = 34
        versionCode = 105
        versionName = (project.findProperty("versionName") as String?) ?: "0.1.5"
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

dependencies {
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("com.google.android.material:material:1.11.0")
    implementation("androidx.constraintlayout:constraintlayout:2.1.4")
}
