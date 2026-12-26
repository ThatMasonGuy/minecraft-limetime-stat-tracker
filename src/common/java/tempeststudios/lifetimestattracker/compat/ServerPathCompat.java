package tempeststudios.lifetimestattracker.compat;

import net.minecraft.server.MinecraftServer;

import java.io.File;
import java.lang.reflect.Method;
import java.nio.file.Path;

public final class ServerPathCompat {
    private ServerPathCompat() {
    }

    public static String serverDirectoryName(MinecraftServer server) {
        try {
            Method method;
            try {
                method = MinecraftServer.class.getMethod("getServerDirectory");
            } catch (NoSuchMethodException intermediary) {
                try {
                    method = MinecraftServer.class.getMethod("method_3831");
                } catch (NoSuchMethodException srg) {
                    method = MinecraftServer.class.getMethod("m_6237_");
                }
            }
            Object directory = method.invoke(server);
            Path fileName = fileName(directory);
            if (fileName != null) {
                String value = fileName.toString();
                if (!value.isBlank()) {
                    return value;
                }
            }
        } catch (Throwable ignored) {
        }
        return null;
    }

    public static String levelId(MinecraftServer server) {
        try {
            java.lang.reflect.Field storage;
            try {
                storage = MinecraftServer.class.getDeclaredField("storageSource");
            } catch (NoSuchFieldException intermediary) {
                try {
                    storage = MinecraftServer.class.getDeclaredField("field_23784");
                } catch (NoSuchFieldException srg) {
                    storage = MinecraftServer.class.getDeclaredField("f_129744_");
                }
            }
            storage.setAccessible(true);
            Object source = storage.get(server);
            Method method;
            try {
                method = source.getClass().getMethod("getLevelId");
            } catch (NoSuchMethodException intermediary) {
                try {
                    method = source.getClass().getMethod("method_27005");
                } catch (NoSuchMethodException srg) {
                    method = source.getClass().getMethod("m_78277_");
                }
            }
            return (String) method.invoke(source);
        } catch (ReflectiveOperationException ignored) {
            return null;
        }
    }

    private static Path fileName(Object directory) {
        if (directory instanceof Path path) {
            return path.getFileName();
        }
        if (directory instanceof File file) {
            Path path = file.toPath();
            return path.getFileName();
        }
        return null;
    }
}
