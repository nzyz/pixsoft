-optimizationpasses 5
-overloadaggressively
-dontpreverify
-repackageclasses 'o'
-allowaccessmodification

-keep class **.R
-keep class **.R$* {
    <fields>;
}

# Keep the source line when using ProGuard
-keepattributes SourceFile,LineNumberTable
-renamesourcefileattribute SourceFile

# Room creates its databases by reflection (WorkManager's WorkDatabase_Impl runs at app start).
# Room 2.6.1's own rule keeps the class but not its constructor, and since AGP 9 R8 removes
# a constructor no rule names, which crashed release builds on launch.
-keep class * extends androidx.room.RoomDatabase { <init>(); }
