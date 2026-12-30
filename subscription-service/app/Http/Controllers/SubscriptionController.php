<?php

namespace App\Http\Controllers;

use App\Models\Subscription;
use Illuminate\Http\Request;

class SubscriptionController extends Controller
{
    private function userId(Request $request): int
    {
        return (int) $request->header('X-User-Id');
    }

    public function index(Request $request)
    {
        return Subscription::where('user_id', $this->userId($request))->get();
    }

    public function store(Request $request)
    {
        $data = $request->validate([
            'location_id' => 'required|string',
            'location_name' => 'required|string',
            'active' => 'sometimes|boolean',
        ]);
        $data['user_id'] = $this->userId($request);

        $sub = Subscription::updateOrCreate(
            ['user_id' => $data['user_id'], 'location_id' => $data['location_id']],
            $data
        );
        return response()->json($sub, 201);
    }

    public function destroy(Request $request, $id)
    {
        $sub = Subscription::where('user_id', $this->userId($request))->findOrFail($id);
        $sub->delete();
        return response()->json(['deleted' => true]);
    }
}