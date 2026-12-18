package tempeststudios.lifetimestattracker.compat;

import net.minecraft.commands.CommandSourceStack;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.lang.reflect.Method;
import java.util.function.Predicate;

public final class ServerPermissionCompat {
    private ServerPermissionCompat() {
    }

    public static boolean canRunIdentityCommand(CommandSourceStack source) {
        return source.getPlayer() == null || isOp(source.getServer(), source.getPlayer());
    }

    /**
     * Newer Fabric command registration accepts only serializable/native permission
     * predicates. Wrap the same operator-membership check using Fabric's custom
     * predicate API when present. Do not substitute an operator level check:
     * existing behavior allows all non-player sources and every listed operator.
     */
    @SuppressWarnings("unchecked")
    public static Predicate<CommandSourceStack> identityCommandRequirement() {
        try {
            Class<?> predicates = Class.forName("net.fabricmc.fabric.api.permission.v1.PermissionPredicates");
            Method custom = predicates.getMethod("custom", Predicate.class, boolean.class);
            Class<?> context = Class.forName("net.fabricmc.fabric.api.permission.v1.PermissionContext");
            Class<?> key = Class.forName("net.fabricmc.fabric.api.permission.v1.PermissionContext$Key");
            Object sourceKey = context.getField("COMMAND_SOURCE_STACK").get(null);
            Method get = context.getMethod("get", key);
            Predicate<Object> actualSourceCheck = permissionContext -> {
                try {
                    Object source = get.invoke(permissionContext, sourceKey);
                    return source instanceof CommandSourceStack stack && canRunIdentityCommand(stack);
                } catch (ReflectiveOperationException e) {
                    // No concrete server command source: never grant access.
                    return false;
                }
            };
            return (Predicate<CommandSourceStack>) custom.invoke(null, actualSourceCheck, false);
        } catch (ClassNotFoundException | NoSuchMethodException legacy) {
            // Fabric API before the custom predicate helper accepted the source predicate.
            return ServerPermissionCompat::canRunIdentityCommand;
        } catch (ReflectiveOperationException failure) {
            throw new IllegalStateException("Unable to adapt the Lifetime Stat Tracker command permission.", failure);
        }
    }

    public static boolean isOp(MinecraftServer server, ServerPlayer player) {
        Object playerList = server.getPlayerList();
        return isOp(playerList, invoke(player, "nameAndId"))
                || isOp(playerList, invoke(player, "method_72498"))
                || isOp(playerList, player.getGameProfile());
    }

    private static boolean isOp(Object playerList, Object identity) {
        if (playerList == null || identity == null) {
            return false;
        }

        try {
            Method method = findIsOp(playerList.getClass(), identity.getClass());
            if (method == null) {
                return false;
            }
            Object result = method.invoke(playerList, identity);
            return result instanceof Boolean value && value;
        } catch (Throwable ignored) {
            return false;
        }
    }

    private static Method findIsOp(Class<?> playerListClass, Class<?> identityClass) {
        for (Method method : playerListClass.getMethods()) {
            if ((method.getName().equals("isOp") || method.getName().equals("method_14569"))
                    && method.getParameterCount() == 1
                    && method.getParameterTypes()[0].isAssignableFrom(identityClass)) {
                return method;
            }
        }
        return null;
    }

    private static Object invoke(Object target, String methodName) {
        if (target == null) {
            return null;
        }

        try {
            return target.getClass().getMethod(methodName).invoke(target);
        } catch (Throwable ignored) {
            return null;
        }
    }
}
