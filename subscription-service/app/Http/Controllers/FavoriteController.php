<?php

namespace App\Http\Controllers;

use App\Models\Favorite;
use Illuminate\Http\Request;

class FavoriteController extends Controller
{
    private function userId(Request $request): int
    {
        // Gateway meneruskan X-User-Id header dari JWT
        return (int) $request->header('X-User-Id');
    }

    public function index(Request $request)
    {
        return Favorite::where('user_id', $this->userId($request))->get();
    }

    public function store(Request $request)
    {
        $data = $request->validate([
            'location_id' => 'required|string',
            'location_name' => 'required|string',
            'lat' => 'nullable|numeric',
            'lon' => 'nullable|numeric',
        ]);
        $data['user_id'] = $this->userId($request);

        $fav = Favorite::updateOrCreate(
            ['user_id' => $data['user_id'], 'location_id' => $data['location_id']],
            $data
        );
        return response()->json($fav, 201);
    }

    public function destroy(Request $request, $id)
    {
        $fav = Favorite::where('user_id', $this->userId($request))->findOrFail($id);
        $fav->delete();
        return response()->json(['deleted' => true]);
    }
}