package tempeststudios.lifetimestattracker.compat.client;

public final class AdvancementIdCompat {
    private AdvancementIdCompat() {
    }

    public static String idString(Object advancementKey) {
        if (advancementKey == null) {
            return null;
        }

        Object id = invokeNoArg(advancementKey, "id");
        if (id == null) {
            id = invokeNoArg(advancementKey, "getId");
        }
        // Intermediary names of AdvancementHolder.id and legacy Advancement.getId.
        if (id == null) id = invokeNoArg(advancementKey, "comp_1919");
        if (id == null) id = invokeNoArg(advancementKey, "method_688");
        // Forge SRG record accessor on 1.20.2+ and Advancement.getId before it.
        if (id == null) id = invokeNoArg(advancementKey, "f_291758_");
        if (id == null) id = invokeNoArg(advancementKey, "m_138327_");
        return id != null ? id.toString() : advancementKey.toString();
    }

    private static Object invokeNoArg(Object target, String methodName) {
        try {
            return target.getClass().getMethod(methodName).invoke(target);
        } catch (Throwable ignored) {
            return null;
        }
    }
}
