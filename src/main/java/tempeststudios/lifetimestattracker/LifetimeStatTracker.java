package tempeststudios.lifetimestattracker;

import net.fabricmc.api.DedicatedServerModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.server.level.ServerPlayer;
import tempeststudios.lifetimestattracker.compat.NetworkPayloadCompat;
import tempeststudios.lifetimestattracker.compat.ServerPermissionCompat;

public class LifetimeStatTracker implements DedicatedServerModInitializer {
    @Override
    public void onInitializeServer() {
        NetworkPayloadCompat.registerPayloads();
        ServerTracker tracker = new ServerTracker(new ServerTracker.Transport() {
            public boolean canSend(ServerPlayer player) {
                return NetworkPayloadCompat.canSendIdentity(player);
            }

            public int send(ServerPlayer player, int version, String world, String display) {
                return NetworkPayloadCompat.sendWorldIdentity(player, version, world, display);
            }
        });
        NetworkPayloadCompat.registerServerReceiver(tracker::request);
        ServerPlayConnectionEvents.JOIN.register((handler, sender, server) -> tracker.join(handler.player, server));
        ServerTickEvents.END_SERVER_TICK.register(tracker::sendScheduledIdentities);
        CommandRegistrationCallback.EVENT.register((dispatcher, context, environment) ->
                tracker.registerCommands(dispatcher, ServerPermissionCompat.identityCommandRequirement()));
        LifetimeStatTrackerServerSmokeTest.registerIfEnabled();
    }
}
