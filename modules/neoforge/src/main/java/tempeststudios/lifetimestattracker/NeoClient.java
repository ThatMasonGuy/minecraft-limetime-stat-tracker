package tempeststudios.lifetimestattracker;

import net.minecraft.client.Minecraft;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.protocol.common.ServerboundCustomPayloadPacket;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;
import net.neoforged.neoforge.common.NeoForge;

final class NeoClient {
    static void install(NeoTransport transport) {
        IEventBus events = NeoForge.EVENT_BUS;
        ClientTracker<CommandSourceStack> tracker = new ClientTracker<>(
                (source, text) -> Minecraft.getInstance().player.sendSystemMessage(text), NeoClient::request);
        transport.receive = (id, name) -> {
            LifetimeStatsManager.get().onServerWorldIdentity(id, name);
            LifetimeStatsManager.get().requestStatsNow("server-world-identity", true);
        };
        events.addListener(RegisterClientCommandsEvent.class, event -> tracker.registerCommands(event.getDispatcher()));
        events.addListener(ClientPlayerNetworkEvent.LoggingIn.class, event -> tracker.join());
        events.addListener(ClientPlayerNetworkEvent.LoggingOut.class, event -> tracker.disconnect());
        events.addListener(ClientTickEvent.Post.class, event -> {
            LifetimeStatsManager.get().init(FMLPaths.GAMEDIR.get(), FMLPaths.CONFIGDIR.get());
            tracker.tick(Minecraft.getInstance().player != null);
        });
    }

    private static boolean request(int version) {
        var connection = Minecraft.getInstance().getConnection();
        if (connection == null || !NeoTransport.hasChannel(connection, NeoTransport.WorldIdentityRequestPayload.TYPE)) return false;
        connection.send(new ServerboundCustomPayloadPacket(new NeoTransport.WorldIdentityRequestPayload(version)));
        return true;
    }
}
