<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use PhpAmqpLib\Connection\AMQPStreamConnection;
use App\Models\Subscription;
use App\Models\Notification;
use Illuminate\Support\Facades\Log;

class ConsumeWeatherEvents extends Command
{
    protected $signature = 'weather:consume';
    protected $description = 'Consume weather.updated events from RabbitMQ';

    public function handle()
    {
        $connection = new AMQPStreamConnection(
            env('RABBITMQ_HOST', 'rabbitmq'),
            (int) env('RABBITMQ_PORT', 5672),
            env('RABBITMQ_USER', 'app'),
            env('RABBITMQ_PASS', 'secret')
        );
        $channel = $connection->channel();
        $channel->exchange_declare('weather.events', 'topic', false, true, false);
        $channel->queue_declare('subscription.weather', false, true, false, false);
        $channel->queue_bind('subscription.weather', 'weather.events', 'weather.updated');

        $this->info('Waiting for weather.updated events...');

        $callback = function ($msg) {
            $event = json_decode($msg->body, true);
            Log::info('weather.updated received', $event);

            $subs = Subscription::where('location_id', $event['location_id'])
                ->where('active', true)->get();

            foreach ($subs as $sub) {
                Notification::create([
                    'user_id' => $sub->user_id,
                    'location_id' => $event['location_id'],
                    'title' => "Cuaca diperbarui: " . ($event['location']['name'] ?? $event['location_id']),
                    'body' => ($event['current']['temperature_2m'] ?? '?') . "°C, kelembapan "
                        . ($event['current']['relative_humidity_2m'] ?? '?') . "%",
                    'payload' => $event,
                ]);
            }
            $msg->ack();
        };

        $channel->basic_consume('subscription.weather', '', false, false, false, false, $callback);
        while ($channel->is_consuming()) {
            $channel->wait();
        }
    }
}