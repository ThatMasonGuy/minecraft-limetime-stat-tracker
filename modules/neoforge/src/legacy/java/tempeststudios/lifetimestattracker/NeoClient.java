package tempeststudios.lifetimestattracker;

import net.minecraft.client.Minecraft;
import net.minecraft.commands.CommandSourceStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.event.TickEvent;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;
import net.neoforged.neoforge.common.NeoForge;

final class NeoClient {
    static void install(LegacyNetwork transport) {
        IEventBus events = NeoForge.EVENT_BUS;
        ClientTracker<CommandSourceStack> tracker = new ClientTracker<>(
                (source, text) -> Minecraft.getInstance().player.sendSystemMessage(text), version -> request(transport, version));
        transport.receive = (id, name) -> {
            LifetimeStatsManager.get().onServerWorldIdentity(id, name);
            LifetimeStatsManager.get().requestStatsNow("server-world-identity", true);
        };
        events.addListener(RegisterClientCommandsEvent.class, event -> tracker.registerCommands(event.getDispatcher()));
        events.addListener(ClientPlayerNetworkEvent.LoggingIn.class, event -> tracker.join());
        events.addListener(ClientPlayerNetworkEvent.LoggingOut.class, event -> tracker.disconnect());
        events.addListener(TickEvent.ClientTickEvent.class, event -> {
            if (event.phase != TickEvent.Phase.END) return;
            LifetimeStatsManager.get().init(FMLPaths.GAMEDIR.get(), FMLPaths.CONFIGDIR.get());
            tracker.tick(Minecraft.getInstance().player != null);
        });
    }

    private static boolean request(LegacyNetwork network, int version) {
        var connection = Minecraft.getInstance().getConnection();
        return connection != null && network.request(connection, connection.getConnection(), version);
    }
}
