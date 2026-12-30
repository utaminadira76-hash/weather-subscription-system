<?php

namespace App\Http\Controllers;

use App\Models\Notification;
use Illuminate\Http\Request;

class NotificationController extends Controller
{
    private function userId(Request $request): int
    {
        return (int) $request->header('X-User-Id');
    }

    public function index(Request $request)
    {
        $query = Notification::where('user_id', $this->userId($request))
            ->orderByDesc('created_at');
        if ($request->query('unread') === 'true') {
            $query->whereNull('read_at');
        }
        return $query->limit(50)->get();
    }

    public function markRead(Request $request, $id)
    {
        $n = Notification::where('user_id', $this->userId($request))->findOrFail($id);
        $n->read_at = now();
        $n->save();
        return response()->json($n);
    }
}