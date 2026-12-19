package tempeststudios.lifetimestattracker.compat.client;

import net.minecraft.core.Registry;
import java.lang.reflect.Method;

public final class RegistryKeyCompat {
    // Resolve once against the public interface. The return descriptor changes
    // at 1.21.11 and Fabric production uses intermediary method names.
    private static final Method GET_KEY = lookup();

    private RegistryKeyCompat() {}

    private static Method lookup() {
        try {
            try {
                return Registry.class.getMethod("getKey", Object.class);
            } catch (NoSuchMethodException intermediary) {
                return Registry.class.getMethod("method_10221", Object.class);
            }
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException("Unsupported registry lookup", e);
        }
    }

    public static String keyString(Object registry, Object value, String fallback) {
        if (registry == null || value == null) return fallback;
        try {
            Object key = GET_KEY.invoke(registry, value);
            return key != null ? key.toString() : fallback;
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException("Cannot read registry key", e);
        }
    }
}
