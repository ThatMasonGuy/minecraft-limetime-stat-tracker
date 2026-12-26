package tempeststudios.lifetimestattracker.compat;

import net.minecraft.commands.CommandSourceStack;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.lang.reflect.Method;
import java.util.function.Predicate;

public final class OperatorAccess {
    private OperatorAccess() {}

    @SuppressWarnings("unchecked")
    public static Predicate<CommandSourceStack> commandVisibility() {
        try {
            // CommandBox (26.4+) rejects arbitrary predicates when building the
            // suggestion tree. The shared executor checks the actual player
            // against the op list even when the command is visible to everyone.
            Class.forName("net.minecraft.commands.CommandBox");
            return (Predicate<CommandSourceStack>) Class.forName("net.minecraft.server.permissions.PermissionProviderCheck")
                    .getField("ALWAYS_PASS").get(null);
        } catch (ClassNotFoundException oldCommandTree) {
            return OperatorAccess::canRunIdentityCommand;
        } catch (ReflectiveOperationException failure) {
            throw new IllegalStateException("Unsupported command suggestions", failure);
        }
    }

    public static boolean canRunIdentityCommand(CommandSourceStack source) {
        return source.getPlayer() == null || isOp(source.getServer(), source.getPlayer());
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
            if ((method.getName().equals("isOp") || method.getName().equals("method_14569")
                    || method.getName().equals("m_11303_"))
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
