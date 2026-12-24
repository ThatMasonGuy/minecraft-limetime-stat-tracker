package tempeststudios.lifetimestattracker;

import net.minecraft.client.Minecraft;
import net.minecraft.commands.CommandSourceStack;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.loading.FMLPaths;

final class ForgeClient {
    static void install(ForgeTransport transport) {
        ClientTracker<CommandSourceStack> tracker = new ClientTracker<>(CommandSourceStack::sendSystemMessage, version -> {
            var listener = Minecraft.getInstance().getConnection();
            return listener != null && transport.request(listener.getConnection(), version);
        });
        transport.receive = (id, name) -> {
            LifetimeStatsManager.get().onServerWorldIdentity(id, name);
            LifetimeStatsManager.get().requestStatsNow("server-world-identity", true);
        };
        ForgeEvents.listen(RegisterClientCommandsEvent.class, event ->
                tracker.registerCommands(event.getDispatcher()));
        ForgeEvents.listen(ClientPlayerNetworkEvent.LoggingIn.class, event -> tracker.join());
        ForgeEvents.listen(ClientPlayerNetworkEvent.LoggingOut.class, event -> tracker.disconnect());
        ForgeEvents.endTick(TickEvent.ClientTickEvent.class, () -> {
            LifetimeStatsManager.get().init(FMLPaths.GAMEDIR.get(), FMLPaths.CONFIGDIR.get());
            tracker.tick(Minecraft.getInstance().player != null);
        });
    }
}
