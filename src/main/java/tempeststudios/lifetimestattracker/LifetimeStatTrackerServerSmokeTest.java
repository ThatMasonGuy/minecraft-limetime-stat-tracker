package tempeststudios.lifetimestattracker;

import com.mojang.brigadier.CommandDispatcher;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.server.MinecraftServer;

import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.concurrent.atomic.AtomicInteger;

public final class LifetimeStatTrackerServerSmokeTest {
    private static final String SMOKE_TEST_PROPERTY = "lifetimestattracker.smokeTest";
    private static final int PASS_AFTER_TICKS = 20;

    private static int ticks;
    private static boolean complete;

    private LifetimeStatTrackerServerSmokeTest() {
    }

    public static void registerIfEnabled() {
        if (!Boolean.getBoolean(SMOKE_TEST_PROPERTY)) {
            return;
        }

        System.out.println("[LifetimeStatTracker] Automated server smoke test armed.");
        ServerTickEvents.END_SERVER_TICK.register(LifetimeStatTrackerServerSmokeTest::tick);
    }

    private static void tick(MinecraftServer server) {
        if (complete) {
            return;
        }

        ticks++;
        if (ticks < PASS_AFTER_TICKS) {
            return;
        }

        complete = true;
        String identitySummary = LifetimeStatTracker.smokeWorldIdentitySummary(server);
        String expectedWorld = System.getProperty("lifetimestattracker.smokeExpectedWorld");
        if (expectedWorld != null && (!identitySummary.contains("worldId=" + expectedWorld + " ")
                || !identitySummary.contains("displayName=" + expectedWorld + " "))) {
            throw new IllegalStateException("Expected identity of the isolated smoke world, got: " + identitySummary);
        }

        executeIdentityCommand(server);

        System.out.println(
                "LIFETIMESTATTRACKER_SERVER_SMOKE_TEST_PASS minecraftProfile="
                        + System.getProperty("lifetimestattracker.smokeMinecraftProfile", "unknown")
                        + " gameVersion="
                        + System.getProperty("lifetimestattracker.smokeGameVersion", "unknown")
                        + " releaseProfile="
                        + System.getProperty("lifetimestattracker.smokeReleaseProfile", "unknown")
                        + " installSet="
                        + System.getProperty("lifetimestattracker.smokeInstallSet", "unknown")
                        + " " + identitySummary
                        + " commandRegistered=true commandExecuted=true"
                        + " expectedWorldVerified=" + (expectedWorld != null)
                        + " injectedMods="
                        + System.getProperty("fabric.addMods", "unknown")
        );
        stopServer(server);
    }

    @SuppressWarnings("unchecked")
    private static void executeIdentityCommand(MinecraftServer server) {
        try {
            Object commands = invokeNoArg(server, "getCommands");
            Object source = invokeNoArg(server, "createCommandSourceStack");
            int result;
            try {
                CommandDispatcher<Object> dispatcher =
                        (CommandDispatcher<Object>) invokeNoArg(commands, "getDispatcher");
                result = dispatcher.execute("lstserver identity", source);
            } catch (NoSuchMethodException newerCommandBox) {
                result = executeThroughCommandBox(commands, source);
            }
            if (result != 1) {
                throw new IllegalStateException("/lstserver identity returned " + result + ", expected 1.");
            }
        } catch (Exception e) {
            throw new IllegalStateException("Server smoke test could not execute /lstserver identity.", e);
        }
    }

    private static int executeThroughCommandBox(Object commands, Object source) throws ReflectiveOperationException {
        // Minecraft 26.4 replaced getDispatcher() with parse/suggestion boxes.
        // Invoke the ordinary command manager and inspect its result callback.
        Class<?> callbackType = Class.forName("net.minecraft.commands.CommandResultCallback");
        AtomicInteger result = new AtomicInteger(Integer.MIN_VALUE);
        Object callback = Proxy.newProxyInstance(callbackType.getClassLoader(), new Class<?>[]{callbackType},
                (proxy, method, args) -> {
                    switch (method.getName()) {
                        case "onResult" -> result.set(Boolean.TRUE.equals(args[0]) ? (Integer) args[1] : 0);
                        case "onSuccess" -> result.set((Integer) args[0]);
                        case "onFailure" -> result.set(0);
                        default -> throw new UnsupportedOperationException(method.toString());
                    }
                    return null;
                });
        source = CommandSourceStack.class.getMethod("withCallback", callbackType).invoke(source, callback);
        commands.getClass().getMethod("performPrefixedCommand", CommandSourceStack.class, String.class)
                .invoke(commands, source, "lstserver identity");
        return result.get();
    }

    private static Object invokeNoArg(Object target, String methodName) throws ReflectiveOperationException {
        Method method = target.getClass().getMethod(methodName);
        return method.invoke(target);
    }

    private static void stopServer(MinecraftServer server) {
        if (invokeStop(server, "halt", new Class<?>[]{boolean.class}, new Object[]{false})) {
            return;
        }
        if (invokeStop(server, "stopServer", new Class<?>[0], new Object[0])) {
            return;
        }
        if (invokeStop(server, "stop", new Class<?>[0], new Object[0])) {
            return;
        }
        throw new IllegalStateException("Server smoke test could not stop the Minecraft server.");
    }

    private static boolean invokeStop(
            MinecraftServer server,
            String methodName,
            Class<?>[] parameterTypes,
            Object[] arguments) {
        try {
            Method method = findMethod(methodName, parameterTypes);
            method.invoke(server, arguments);
            return true;
        } catch (Throwable ignored) {
            return false;
        }
    }

    private static Method findMethod(String methodName, Class<?>[] parameterTypes) throws NoSuchMethodException {
        try {
            return MinecraftServer.class.getMethod(methodName, parameterTypes);
        } catch (NoSuchMethodException ignored) {
            Method method = MinecraftServer.class.getDeclaredMethod(methodName, parameterTypes);
            method.setAccessible(true);
            return method;
        }
    }
}
