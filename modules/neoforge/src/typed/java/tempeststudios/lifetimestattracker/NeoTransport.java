package tempeststudios.lifetimestattracker;

import java.util.function.BiConsumer;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.neoforged.neoforge.network.registration.NetworkRegistry;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.server.ServerLifecycleHooks;

final class NeoTransport implements ServerTracker.Transport {
    BiConsumer<String, String> receive = (id, name) -> {};

    void register(RegisterPayloadHandlersEvent event, ServerTracker tracker) {
        var registry = event.registrar("1").optional();
        registry.playToClient(WorldIdentityPayload.TYPE, WorldIdentityPayload.CODEC,
                (payload, ctx) -> receive.accept(payload.worldId(), payload.displayName()));
        registry.playToClient(WorldIdentityV2Payload.TYPE, WorldIdentityV2Payload.CODEC,
                (payload, ctx) -> receive.accept(payload.worldId(), payload.displayName()));
        registry.playToServer(WorldIdentityRequestPayload.TYPE, WorldIdentityRequestPayload.CODEC,
                (payload, ctx) -> tracker.request((ServerPlayer) ctx.player(),
                        ServerLifecycleHooks.getCurrentServer(), payload.protocolVersion()));
    }

    public boolean canSend(ServerPlayer player) {
        return hasChannel(player.connection, WorldIdentityV2Payload.TYPE)
                || hasChannel(player.connection, WorldIdentityPayload.TYPE);
    }

    public int send(ServerPlayer player, int version, String world, String display) {
        if (hasChannel(player.connection, WorldIdentityV2Payload.TYPE)) {
            PacketDistributor.sendToPlayer(player, new WorldIdentityV2Payload(version, world, display));
            return version;
        }
        if (hasChannel(player.connection, WorldIdentityPayload.TYPE)) {
            PacketDistributor.sendToPlayer(player, new WorldIdentityPayload(world, display));
            return 0;
        }
        return -1;
    }

    private static <T extends CustomPacketPayload> CustomPacketPayload.Type<T> channel(String path) {
        // The constructor takes ResourceLocation through 1.21.10, Identifier later.
        try {
            var constructor = CustomPacketPayload.Type.class.getConstructors()[0];
            Class<?> id = constructor.getParameterTypes()[0];
            Object value = id.getMethod("tryBuild", String.class, String.class)
                    .invoke(null, "lifetime_stat_tracker", path);
            @SuppressWarnings("unchecked")
            var type = (CustomPacketPayload.Type<T>) constructor.newInstance(value);
            return type;
        } catch (ReflectiveOperationException failure) {
            throw new IllegalStateException("Cannot create identity channel " + path, failure);
        }
    }

    static boolean hasChannel(Object listener, CustomPacketPayload.Type<?> type) {
        // 20.5 uses separate server and client listener interfaces.
        try {
            Object id = type.getClass().getMethod("id").invoke(type);
            for (var method : NetworkRegistry.class.getMethods()) {
                if (method.getName().equals("hasChannel") && method.getParameterCount() == 2
                        && method.getParameterTypes()[0].isInstance(listener)) {
                    return (boolean) method.invoke(null, listener, id);
                }
            }
            throw new IllegalStateException("Missing NeoForge channel check");
        } catch (ReflectiveOperationException failure) {
            throw new IllegalStateException("Cannot check identity channel", failure);
        }
    }

    public record WorldIdentityPayload(String worldId, String displayName) implements CustomPacketPayload {
        public static final CustomPacketPayload.Type<WorldIdentityPayload> TYPE =
                channel("world_identity");
        public static final StreamCodec<RegistryFriendlyByteBuf, WorldIdentityPayload> CODEC =
                CustomPacketPayload.codec(
                        (payload, buf) -> {
                            buf.writeUtf(payload.worldId(), 256);
                            buf.writeUtf(payload.displayName(), 256);
                        },
                        buf -> new WorldIdentityPayload(buf.readUtf(256), buf.readUtf(256)));

        @Override
        public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record WorldIdentityV2Payload(int protocolVersion, String worldId, String displayName)
            implements CustomPacketPayload {
        public static final CustomPacketPayload.Type<WorldIdentityV2Payload> TYPE =
                channel("world_identity_v2");
        public static final StreamCodec<RegistryFriendlyByteBuf, WorldIdentityV2Payload> CODEC =
                CustomPacketPayload.codec(
                        (payload, buf) -> {
                            buf.writeVarInt(payload.protocolVersion());
                            buf.writeUtf(payload.worldId(), 256);
                            buf.writeUtf(payload.displayName(), 256);
                        },
                        buf -> new WorldIdentityV2Payload(buf.readVarInt(), buf.readUtf(256), buf.readUtf(256)));

        @Override
        public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record WorldIdentityRequestPayload(int protocolVersion) implements CustomPacketPayload {
        public static final CustomPacketPayload.Type<WorldIdentityRequestPayload> TYPE =
                channel("world_identity_request");
        public static final StreamCodec<RegistryFriendlyByteBuf, WorldIdentityRequestPayload> CODEC =
                CustomPacketPayload.codec(
                        (payload, buf) -> buf.writeVarInt(payload.protocolVersion()),
                        buf -> new WorldIdentityRequestPayload(buf.readVarInt()));

        @Override
        public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }
}
