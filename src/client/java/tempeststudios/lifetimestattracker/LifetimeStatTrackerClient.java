package tempeststudios.lifetimestattracker;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import net.fabricmc.fabric.api.client.command.v2.FabricClientCommandSource;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import tempeststudios.lifetimestattracker.compat.NetworkPayloadCompat;
import tempeststudios.lifetimestattracker.compat.client.ClientNetworkPayloadCompat;

public class LifetimeStatTrackerClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        NetworkPayloadCompat.registerPayloads();
        ClientNetworkPayloadCompat.registerClientReceivers();
        FabricLoader loader = FabricLoader.getInstance();
        LifetimeStatsManager.get().init(loader.getGameDir(), loader.getConfigDir());
        LifetimeStatTrackerSmokeTest.registerIfEnabled();

        ClientTracker<FabricClientCommandSource> tracker = new ClientTracker<>(
                FabricClientCommandSource::sendFeedback, ClientNetworkPayloadCompat::requestServerWorldIdentity);
        ClientCommandRegistrationCallback.EVENT.register((dispatcher, context) -> tracker.registerCommands(dispatcher));
        ClientPlayConnectionEvents.JOIN.register((handler, sender, client) -> tracker.join());
        ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> tracker.disconnect());
        ClientTickEvents.END_CLIENT_TICK.register(client -> tracker.tick(client.player != null));
    }
}
