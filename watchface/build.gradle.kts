plugins {
    id("com.android.application")
}

android {
    namespace = "com.deploydulupulangnanti.craftwatch.watchface"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.deploydulupulangnanti.craftwatch"
        minSdk = 33
        targetSdk = 35
        versionCode = 101
        versionName = "1.0.0"
    }
    buildTypes {
        debug { isMinifyEnabled = true }
        release { isMinifyEnabled = true }
    }
    sourceSets["main"].res.srcDir("../shared/res")
}

apply(from = rootProject.file("gradle/release-signing.gradle"))
