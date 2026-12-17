import gegede.builder
from duneggd.LocalTools import localtools as ltools
from gegede import Quantity as Q

class GrainBuilder(gegede.builder.Builder):

    defaults = dict(
        configuration                = None,

        ExtVesselThickness           = None,
        ExtVesselHeight              = None,
        ExtVesselLength              = None,

        CarbonFiberThickness         = None,
        HoneycombThickness           = None,
        SteelThickness               = None,

        EndcapThickness              = None,
        InEndcapRingOuterHeight      = None,
        InEndcapRingLength           = None,

        LArThickness                 = None,
        LArHeight                    = None,
        LArLength                    = None,

        # inner vessel Large flanges along Y
        YLargeFlangeYcoords          = None,
        YLargeFlangeInnerDiameter    = None,
        YLargeFlangeOuterDiameter    = None,
        YLargeFlangeHeight           = None,
        YLargeFlangeCapDiameter  = None,
        YLargeFlangeCapThickness = None,
        
        # inner vessel Small flanges along Y
        YSmallFlangeYcoords          = None,
        YSmallFlangeInnerDiameter    = None,
        YSmallFlangeOuterDiameter    = None,
        YSmallFlangeHeight           = None,
        YSmallFlangeCapDiameter  = None,
        YSmallFlangeCapThickness = None,

        # inner vessel Small flanges along X
        XSmallFlangeXcoords          = None,
        XSmallFlangeInnerDiameter    = None,
        XSmallFlangeOuterDiameter    = None,
        XSmallFlangeHeight           = None,
        XSmallFlangeCapDiameter  = None,
        XSmallFlangeCapThickness = None,
        
        IBarLength                   = None, 
        IBarOuterHeight              = None,
        IBarElementThickness         = None,
        IBarEndcapDist               = None
        
    )

    def configure( self, **kwds):
        # super() returns a proxy for the parent class (gegede.builder.Builder)
        super().configure(**kwds) # sets self.<name> for everything in defaults/cfg
        
        # outer half-axes of the inner steel vessel (the surface the rings and bars sit on)
        self.InVesselOuterHX = self.LArThickness/2 + self.SteelThickness
        self.InVesselOuterHY = self.LArHeight/2    + self.SteelThickness

        self.VacuumThicknessX       = self.ExtVesselThickness/2 - self.CarbonFiberThickness*2 - self.HoneycombThickness - self.InVesselOuterHX
        self.VacuumThicknessY       = self.ExtVesselHeight/2 - self.CarbonFiberThickness*2 - self.HoneycombThickness - self.InVesselOuterHY
        self.VacuumThicknessZ       = self.ExtVesselLength/2 - self.CarbonFiberThickness*2 - self.HoneycombThickness - (self.LArLength/2 + self.EndcapThickness)

    def construct(self, geom):
        print("constructing GRAIN")
        GRAIN_lv = self.constructGRAIN(geom)
        self.add_volume(GRAIN_lv)
    
    def constructGRAIN(self,geom):

        GRAIN_lv, _ = self.constructElTube(geom, "GRAIN_lv",       self.ExtVesselThickness/2, self.ExtVesselHeight/2, self.ExtVesselLength/2)

        ExtVessel_CF1_lv, _   = self.constructElTubeShell(geom, "GRAIN_Ext_vessel_outer_layer_lv",  self.ExtVesselThickness/2, 
                                                                                                self.ExtVesselHeight/2, 
                                                                                                self.ExtVesselLength/2, 
                                                                                                material_thickness = self.CarbonFiberThickness, 
                                                                                                material = "Carbon_fiber")
        
        ExtVessel_Honey_lv, _ = self.constructElTubeShell(geom, "GRAIN_Honeycomb_layer_lv",         self.ExtVesselThickness/2 - self.CarbonFiberThickness, 
                                                                                                self.ExtVesselHeight/2    - self.CarbonFiberThickness, 
                                                                                                self.ExtVesselLength/2    - self.CarbonFiberThickness, 
                                                                                                material_thickness = self.HoneycombThickness,
                                                                                                material = "Vacuum_cryo")
        
        ExtVessel_CF2_lv, _   = self.constructElTubeShell(geom, "GRAIN_Ext_vessel_inner_layer_lv",  self.ExtVesselThickness/2 - self.CarbonFiberThickness - self.HoneycombThickness, 
                                                                                                self.ExtVesselHeight/2    - self.CarbonFiberThickness - self.HoneycombThickness, 
                                                                                                self.ExtVesselLength/2    - self.CarbonFiberThickness - self.HoneycombThickness, 
                                                                                                material_thickness = self.CarbonFiberThickness, 
                                                                                                material = "Carbon_fiber")
        # construct the complex InnerVessel shape and volume in a dedicated function
        InnerVessel_lv, InnerVessel_shape = self.constructInnerVessel(geom)
        # return the LAr shape and volume 
        LAr_lv, LAr_shape            = self.constructElTube(geom,     "GRAIN_LAr_lv",           self.LArThickness/2, 
                                                                                                self.LArHeight/2, 
                                                                                                self.LArLength/2, 
                                                                                                material = "LAr")     
        # subtract InnerVessel_shape and LAr_shape from an ElTubeShape to define the vacuum volume
        vacuum_lv          = self.constructVacuum(geom, InnerVessel_shape, LAr_shape)
        # construct the I-bar reinforcement rings around the inner vessel
        self.constructIBars(geom, vacuum_lv)
        # construct the large flanges along the Y axis(needs the inner vessel volume and vacuum volume)
        self.constructEndcapFlanges(geom, InnerVessel_lv, vacuum_lv, "YLargeFlange",
                                    in_d         = self.YLargeFlangeInnerDiameter,
                                    out_d        = self.YLargeFlangeOuterDiameter,
                                    height       = self.YLargeFlangeHeight,
                                    cf_d         = self.YLargeFlangeCapDiameter,
                                    cf_thickness = self.YLargeFlangeCapThickness,
                                    y            = self.YLargeFlangeYcoords)
        # construct the small flanges along the Y axis
        self.constructEndcapFlanges(geom, InnerVessel_lv, vacuum_lv, "YSmallFlange",
                                    in_d         = self.YSmallFlangeInnerDiameter,
                                    out_d        = self.YSmallFlangeOuterDiameter,
                                    height       = self.YSmallFlangeHeight,
                                    cf_d         = self.YSmallFlangeCapDiameter,
                                    cf_thickness = self.YSmallFlangeCapThickness,
                                    y            = self.YSmallFlangeYcoords)
        # construct the small flanges along the X axis
        self.constructEndcapFlanges(geom, InnerVessel_lv, vacuum_lv, "XSmallFlange",
                                    in_d         = self.XSmallFlangeInnerDiameter,
                                    out_d        = self.XSmallFlangeOuterDiameter,
                                    height       = self.XSmallFlangeHeight,
                                    cf_d         = self.XSmallFlangeCapDiameter,
                                    cf_thickness = self.XSmallFlangeCapThickness,
                                    x            = self.XSmallFlangeXcoords)

        LAr_lv.params.append(("SensDet", 'LArHit'))

        self.placeSubVolume(geom, GRAIN_lv, ExtVessel_CF1_lv)
        self.placeSubVolume(geom, GRAIN_lv, ExtVessel_Honey_lv)
        self.placeSubVolume(geom, GRAIN_lv, ExtVessel_CF2_lv)
        self.placeSubVolume(geom, GRAIN_lv, vacuum_lv)
        self.placeSubVolume(geom, GRAIN_lv, InnerVessel_lv)
        self.placeSubVolume(geom, GRAIN_lv, LAr_lv)
        
        return GRAIN_lv

    def constructElTubeShellShape(self, geom, name, hx, hy, hz, tx, ty, tz):
        outer = geom.shapes.EllipticalTube(name + "_out", dx=hx,      dy=hy,      dz=hz)
        inner = geom.shapes.EllipticalTube(name + "_in",  dx=hx - tx, dy=hy - ty, dz=hz - tz)
        return geom.shapes.Boolean(name + "_shape", type="subtraction", first=outer, second=inner, rot='noRotate')

    def constructElTubeShell(self, geom, name, half_thickness, half_heigth, half_length, material_thickness, material="Air35C"):

        if type(material_thickness)==type(Q("0mm")):
            material_thickness_x, material_thickness_y, material_thickness_z = material_thickness, material_thickness, material_thickness
        else:
            material_thickness_x, material_thickness_y, material_thickness_z = material_thickness[0], material_thickness[1], material_thickness[2]
        
        tube_shell_shape           = self.constructElTubeShellShape(geom, name, hx = half_thickness, hy = half_heigth, hz = half_length, 
                                                                tx = material_thickness_x, 
                                                                ty = material_thickness_y, 
                                                                tz = material_thickness_z)
        tube_shell_lv   = geom.structure.Volume(name, material = material, shape = tube_shell_shape)
        return tube_shell_lv, tube_shell_shape
    
    def constructElTubeShape(self, geom, name, half_thickness, half_heigth, half_length):
        return geom.shapes.EllipticalTube(name + "_shape", dx=half_thickness, dy=half_heigth, dz=half_length)

    def constructElTube(self, geom, name, half_thickness, half_heigth, half_length, material="Air35C"):

        tube_shape = self.constructElTubeShape(geom, name, half_thickness, half_heigth, half_length)
        tube       = geom.structure.Volume(name, material = material, shape = tube_shape)
        return tube, tube_shape
    
    def constructVesselLayerShape(self, geom, name, base_HX, base_HY, offset, thickness, half_length):
        """Elliptical shell around one of the vessels: starts `offset` from its outer surface (base_radius), `thickness` thick radially"""
        r_out = offset + thickness
        return self.constructElTubeShellShape(geom, name, base_HX + r_out, base_HY + r_out,
                                              half_length, thickness, thickness, Q("0mm"))
    
    def constructInnerVessel(self, geom):
        """Inner steel vessel: elliptical shell + two off-centre end-cap rings, merged into one volume."""
        vessel_shape = self.constructElTubeShellShape(geom, "GRAIN_inner_vessel",
                self.InVesselOuterHX,
                self.InVesselOuterHY,
                self.LArLength/2    + self.EndcapThickness,
                self.SteelThickness, self.SteelThickness, self.EndcapThickness)

        # radial height of the ring from the full outer height (as in the drawing)
        ring_height = self.InEndcapRingOuterHeight / 2 - self.InVesselOuterHY
        endcap_ring_shape = self.constructVesselLayerShape(geom, "InEndcapRing",
                self.InVesselOuterHX,
                self.InVesselOuterHY,
                Q("0mm"),
                ring_height, self.InEndcapRingLength / 2)

        ring_dz = self.LArLength/2 + self.EndcapThickness - self.InEndcapRingLength/2
        # define the endcap ring shapes
        pos_p = geom.structure.Position("InEndcapRing_pos_p", Q("0mm"), Q("0mm"),  ring_dz)
        pos_m = geom.structure.Position("InEndcapRing_pos_m", Q("0mm"), Q("0mm"), -ring_dz)
                
        # define the united volume
        u1 = geom.shapes.Boolean("GRAIN_inner_vessel_u1", type="union",
                                first=vessel_shape, second=endcap_ring_shape, pos=pos_p, rot='noRotate')
        u2 = geom.shapes.Boolean("GRAIN_inner_vessel_u2", type="union",
                                first=u1, second=endcap_ring_shape, pos=pos_m, rot='noRotate')
        
        # return both subvolume and shape (the latter to be subtracted to the vacuum volume)
        inner_vessel_lv = geom.structure.Volume("GRAIN_inner_vessel_lv", material="Steel", shape=u2)
        return inner_vessel_lv, u2
    
    def constructEndcapFlanges(self, geom, vessel_lv, vacuum_lv, name,
                               in_d, out_d, height, cf_d, cf_thickness,
                               x=Q("0mm"), y=Q("0mm"), sides=(+1, -1)):
        """Group of identical flanges on the endcaps.
        x, y: a single value or a list each; a single value is used for every flange, two lists are paired element by element.
        Inside the endcap the tube is just an LAr-filled hole (daughter of the inner vessel);
        outside it is a steel tube with an LAr bore, closed by a blind counterflange (daughters of the vacuum)."""
        xs = list(x) if isinstance(x, (list, tuple)) else [x]
        ys = list(y) if isinstance(y, (list, tuple)) else [y]
        n  = max(len(xs), len(ys))
        if len(xs) == 1: xs = xs * n
        if len(ys) == 1: ys = ys * n
        if len(xs) != len(ys):
            raise ValueError(f"{name}: x and y lists have different lengths ({len(xs)} vs {len(ys)})")

        r_in = in_d / 2 # inner tube radius
        r_out = out_d / 2 # outer tube radius
        r_cf = cf_d / 2 # counterflange radius
        z_in  = self.LArLength/2                         # inner face of the endcap
        z_out = self.LArLength/2 + self.EndcapThickness  # outer face of the endcap

        endcap_bore_lv = geom.structure.Volume(f"GRAIN_{name}_endcap_bore_lv", material="LAr",
                            shape=geom.shapes.Tubs(f"GRAIN_{name}_endcap_bore_shape", rmin=Q("0mm"), rmax= r_in, dz=self.EndcapThickness/2))
        tube_lv        = geom.structure.Volume(f"GRAIN_{name}_tube_lv", material="Steel",
                            shape=geom.shapes.Tubs(f"GRAIN_{name}_tube_shape", rmin=Q("0mm"), rmax=r_out, dz=height/2))
        tube_bore_lv   = geom.structure.Volume(f"GRAIN_{name}_tube_bore_lv", material="LAr",
                            shape=geom.shapes.Tubs(f"GRAIN_{name}_tube_bore_shape", rmin=Q("0mm"), rmax=r_in, dz=height/2))
        cf_lv          = geom.structure.Volume(f"GRAIN_{name}_counterflange_lv", material="Steel",
                            shape=geom.shapes.Tubs(f"GRAIN_{name}_counterflange_shape", rmin=Q("0mm"), rmax=r_cf, dz=cf_thickness/2))

        # NOTE: the argon in the flanges is NOT active
        # endcap_bore_lv.params.append(("SensDet", 'LArHit'))
        # tube_bore_lv.params.append(("SensDet", 'LArHit'))

        self.placeSubVolume(geom, tube_lv, tube_bore_lv)

        for i, (fx, fy) in enumerate(zip(xs, ys)):
            for side in sides:
                label = f"_{i}_{'p' if side > 0 else 'n'}"
                self.placeSubVolume(geom, vessel_lv, endcap_bore_lv, pos_x=fx, pos_y=fy, pos_z=side*(z_in + z_out)/2,          label=label)
                self.placeSubVolume(geom, vacuum_lv, tube_lv,        pos_x=fx, pos_y=fy, pos_z=side*(z_out + height/2),         label=label)
                self.placeSubVolume(geom, vacuum_lv, cf_lv,          pos_x=fx, pos_y=fy, pos_z=side*(z_out + height + cf_thickness/2), label=label)


    def constructIBars(self,geom,vacuum_lv):
        """I-bars rings around the inner vessel: constructed as a steel ElTubeShellShape hollowed by two vacuum pockets
        placed in the vacuum at the configured z coordinates"""
        
        # get the thickness of the bar from the full outer height
        bar_height = self.IBarOuterHeight / 2 - self.InVesselOuterHY # radial height of the I profile
        
        # construct the I-bar profiles: start with a full bar 
        bar_shape =  self.constructVesselLayerShape(geom, "GRAIN_IBar",   self.InVesselOuterHX, self.InVesselOuterHY, 
                                                                    Q("0mm"), bar_height, self.IBarLength / 2)
        bar_lv = geom.structure.Volume("GRAIN_IBar_lv", material="Steel", shape=bar_shape)
        
        # hollow the ring on both sides of the bar with vacuum subvolumes (pockets)
        pocket_height = bar_height - 2 * self.IBarElementThickness
        pocket_width = (self.IBarLength - self.IBarElementThickness) / 2
        pocket_shape = self.constructVesselLayerShape(geom, "IBarPocket", self.InVesselOuterHX, self.InVesselOuterHY, self.IBarElementThickness, pocket_height, pocket_width / 2)
        pocket_lv = geom.structure.Volume("GRAIN_IBarPocket_lv", material="Vacuum_cryo", shape=pocket_shape)
        
        # place the two vacuum sub-volumes at the side of bar_lv
        pocket_dz = (pocket_width + self.IBarElementThickness) / 2
        for side, tag in ((+1,"p"), (-1,"n")):
            self.placeSubVolume(geom, bar_lv, pocket_lv, pos_z=side*pocket_dz, label=f"_{tag}")
        
         # one ring per side: IBarEndcapDist = [distance from the +Z endcap, distance from the -Z endcap]
        dists = list(self.IBarEndcapDist) if isinstance(self.IBarEndcapDist, (list, tuple)) else [self.IBarEndcapDist]*2
        for dist, (side, tag) in zip(dists, ((+1,"p"),(-1,"n"))):
            z = side * (self.LArLength/2 + self.EndcapThickness - (dist + self.IBarLength / 2))
            self.placeSubVolume(geom, vacuum_lv, bar_lv, pos_z=z, label=f"_{tag}")

    
    def constructVacuum(self, geom, InnerVesselShape, LAr_shape):
        gap_outer = self.constructElTubeShape(geom, "GRAIN_gap_between_vessels_out",
                        self.ExtVesselThickness/2 - self.CarbonFiberThickness*2 - self.HoneycombThickness,
                        self.ExtVesselHeight/2    - self.CarbonFiberThickness*2 - self.HoneycombThickness,
                        self.ExtVesselLength/2    - self.CarbonFiberThickness*2 - self.HoneycombThickness)
        gap_s1 = geom.shapes.Boolean("GRAIN_gap_s1", type="subtraction",
                                    first=gap_outer, second=InnerVesselShape, rot='noRotate')
        gap_s2 = geom.shapes.Boolean("GRAIN_gap_s2", type="subtraction",
                                    first=gap_s1, second=LAr_shape, rot='noRotate')
        vacuum_lv = geom.structure.Volume("GRAIN_gap_between_vessels_lv", material="Vacuum_cryo", shape=gap_s2)
        return vacuum_lv
    
    def placeSubVolume(self, geom, volume, subvolume, pos_x=Q("0mm"), pos_y=Q("0mm"), pos_z=Q("0mm"), rot_x=Q("0deg"), rot_y=Q("0deg"), rot_z=Q("0deg"), label=""):

        name     = subvolume.name + label
        position = geom.structure.Position(name + "_pos", pos_x, pos_y, pos_z)
        rotation = geom.structure.Rotation(name + "_rot", rot_x, rot_y, rot_z)
        place    = geom.structure.Placement(name + "_place", volume = subvolume.name, pos = position.name, rot = rotation.name)
        
        volume.placements.append(place.name)